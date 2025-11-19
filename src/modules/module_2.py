"""
Módulo 2: Creación de carpetas por meses
"""
import time
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .module_base import BaseModule


# Mapeo de meses en español
SPANISH_MONTHS = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "sep": 9,   # por si acaso
    "sept": 9,  # aparece como "12 sept 2025"
    "oct": 10,
    "nov": 11,
    "dic": 12,
}

# Lista de carpetas de meses
MONTH_FOLDERS = [
    "00 | Portafolio",
    "01 | Enero",
    "02 | Febrero",
    "03 | Marzo",
    "04 | Abril",
    "05 | Mayo",
    "06 | Junio",
    "07 | Julio",
    "08 | Agosto",
    "09 | Septiembre",
    "10 | Octubre",
    "11 | Noviembre",
    "12 | Diciembre",
]


class Module2(BaseModule):
    """
    Módulo 2: Creación de carpetas por meses
    """
    
    def _parse_spanish_date(self, date_str: str) -> datetime:
        """
        Convierte una fecha en formato español a datetime.
        Ejemplo: '21 feb 2023' -> datetime(2023, 2, 21)
        
        Args:
            date_str: Fecha en formato español (ej: "21 feb 2023")
            
        Returns:
            datetime: Objeto datetime con la fecha parseada
            
        Raises:
            ValueError: Si el formato no es válido o el mes no es reconocido
        """
        date_str = date_str.strip().lower()  # "21 feb 2023"
        parts = date_str.split()            # ["21", "feb", "2023"]
        
        if len(parts) != 3:
            raise ValueError(f"Formato de fecha no esperado: {date_str}")
        
        day = int(parts[0])
        month_str = parts[1]
        year = int(parts[2])
        
        month = SPANISH_MONTHS.get(month_str)
        if not month:
            raise ValueError(f"Mes no reconocido: {month_str} en '{date_str}'")
        
        return datetime(year, month, day)
    
    def _get_created_at_column_index(self, table) -> int:
        """
        Obtiene el índice de la columna "Fecha de creación" según la ruta de navegación.
        
        Args:
            table: Elemento de la tabla
            
        Returns:
            int: Índice de la columna "Fecha de creación"
        """
        navigation_route = self.config.NAVIGATION_ROUTE
        
        if navigation_route == "SHARE_LIST":
            # Para SHARE_LIST: encontrar el índice usando el header con abbr
            try:
                header = table.find_element(
                    By.XPATH,
                    self.config.SELECTORS["share_list_created_at_header_xpath"]
                )
                # Obtener todos los headers y encontrar el índice
                headers = table.find_elements(By.CSS_SELECTOR, "th.oj-table-column-header-cell")
                for idx, h in enumerate(headers):
                    if h == header:
                        self.logger.debug(f"Columna 'Fecha de creación' encontrada en índice {idx} para SHARE_LIST")
                        return idx
            except Exception as e:
                self.logger.warning(f"No se pudo encontrar el header de 'Fecha de creación' para SHARE_LIST: {e}")
                # Fallback: intentar con CSS
                try:
                    header = table.find_element(
                        By.CSS_SELECTOR,
                        self.config.SELECTORS["share_list_created_at_header_css"]
                    )
                    headers = table.find_elements(By.CSS_SELECTOR, "th.oj-table-column-header-cell")
                    for idx, h in enumerate(headers):
                        if h == header:
                            self.logger.debug(f"Columna 'Fecha de creación' encontrada en índice {idx} para SHARE_LIST (CSS)")
                            return idx
                except:
                    pass
            # Si no se encuentra, retornar None y el método principal manejará el error
            return None
        else:
            # Para CAMPAIGNS: siempre es el índice 5 (lógica original que funciona correctamente)
            return 5
    
    def _click_row_by_name_preferring_latest_created_at(self, search_name: str) -> bool:
        """
        Busca filas donde la columna 'Nombre' == search_name.
        - Si hay 0 -> retorna False.
        - Si hay 1 -> hace clic normal.
        - Si hay >1 -> CASO ATÍPICO: elige la de 'Fecha de creación' más reciente.
        
        Para CAMPAIGNS: usa data_cells[5] (lógica original que funciona correctamente)
        Para SHARE_LIST: encuentra la columna usando el selector específico
        
        Args:
            search_name: Nombre exacto a buscar en la columna "Nombre"
            
        Returns:
            True si se encontró y se hizo clic exitosamente, False en caso contrario
        """
        driver = self.dashboard_page.driver
        wait = WebDriverWait(driver, self.config.ELEMENT_WAIT_TIMEOUT)
        navigation_route = self.config.NAVIGATION_ROUTE
        
        self.logger.info(f"Buscando el nombre exacto '{search_name}' en la columna 'Nombre' de la tabla...")
        
        try:
            # 1. Esperar la tabla correcta según la ruta
            if navigation_route == "SHARE_LIST":
                table = wait.until(
                    EC.presence_of_element_located((
                        By.CSS_SELECTOR,
                        self.config.SELECTORS["share_list_table_css"]
                    ))
                )
            else:
                # Para CAMPAIGNS: tabla original (lógica que funciona correctamente)
                table = wait.until(
                    EC.presence_of_element_located((
                        By.CSS_SELECTOR,
                        "oj-table#campaigns-launchpad-page-table table.oj-table-element"
                    ))
                )
            
            tbody = table.find_element(By.CSS_SELECTOR, "tbody.oj-table-body")
            rows = tbody.find_elements(By.CSS_SELECTOR, "tr.oj-table-body-row")
            
            self.logger.info(f"Analizando {len(rows)} fila(s) en la tabla...")
            
            # Obtener el índice de la columna "Fecha de creación"
            created_at_index = self._get_created_at_column_index(table)
            if created_at_index is None:
                self.logger.error("No se pudo determinar el índice de la columna 'Fecha de creación'")
                return False
            
            # Guardaremos: (row_index, row_element, created_at_dt, created_at_text)
            candidates = []
            search_name_normalized = search_name.strip()
            
            for idx, row in enumerate(rows, start=1):
                try:
                    # Solo usar td.oj-table-data-cell (ignorar gutter y selector)
                    data_cells = row.find_elements(By.CSS_SELECTOR, "td.oj-table-data-cell")
                    if not data_cells:
                        continue
                    
                    # data_cells[0] -> Nombre
                    name_cell = data_cells[0]
                    try:
                        name_link = name_cell.find_element(By.CSS_SELECTOR, "a.elj-name-icon-text")
                        name_text = name_link.text.strip()
                    except:
                        name_text = name_cell.text.strip()
                    
                    if name_text != search_name_normalized:
                        continue
                    
                    # Obtener Fecha de creación usando el índice determinado
                    if created_at_index >= len(data_cells):
                        self.logger.warning(
                            f"El índice de 'Fecha de creación' ({created_at_index}) excede el número de celdas ({len(data_cells)}) en la fila {idx}"
                        )
                        continue
                    
                    try:
                        created_at_cell = data_cells[created_at_index]
                        created_at_span = created_at_cell.find_element(
                            By.CSS_SELECTOR,
                            "span.elj-data-view-cell-display"
                        )
                        created_at_text = created_at_span.text.strip()  # ej: '23 dic 2024'
                        created_at_dt = self._parse_spanish_date(created_at_text)
                        
                    except Exception as e:
                        self.logger.warning(
                            f"No se pudo obtener/parsear la 'Fecha de creación' en la fila {idx}: {e}"
                        )
                        continue
                    
                    candidates.append((idx, row, created_at_dt, created_at_text))
                    
                except Exception as e:
                    self.logger.debug(f"Error al procesar fila {idx}: {e}")
                    continue
            
            # 2. Manejo de resultados
            if not candidates:
                self.logger.error(f"No se encontró ninguna fila con el nombre '{search_name}'")
                return False
            
            if len(candidates) == 1:
                idx, row, created_at_dt, created_at_text = candidates[0]
                self.logger.info(
                    f"Encontrada 1 coincidencia en la fila {idx} con Fecha de creación {created_at_text} ({created_at_dt.date()})"
                )
            else:
                # CASO ATÍPICO: varias filas con el mismo nombre
                self.logger.warning(
                    f"CASO ATÍPICO: Encontrado {len(candidates)} registros con el mismo nombre '{search_name}'"
                )
                self.logger.warning(f"Coincidencias encontradas en filas: {[c[0] for c in candidates]}")
                
                # Ordenar por Fecha de creación DESC (más reciente primero)
                candidates.sort(key=lambda c: c[2], reverse=True)
                idx, row, created_at_dt, created_at_text = candidates[0]
                
                self.logger.info(
                    "Resolviendo CASO ATÍPICO usando columna 'Fecha de creación': "
                    f"seleccionando fila {idx} con fecha más reciente {created_at_text} ({created_at_dt.date()})"
                )
            
            # 3. Clic en la celda Nombre de la fila seleccionada
            name_cell = row.find_elements(By.CSS_SELECTOR, "td.oj-table-data-cell")[0]
            
            # Estrategias de clic progresivas
            clicked = False
            try:
                link = name_cell.find_element(By.CSS_SELECTOR, "a.elj-name-icon-text")
                try:
                    link.click()
                    clicked = True
                except:
                    try:
                        driver.execute_script("arguments[0].click();", link)
                        clicked = True
                    except:
                        pass
            except:
                pass
            
            if not clicked:
                try:
                    name_cell.click()
                except:
                    try:
                        row.click()
                    except:
                        driver.execute_script("arguments[0].scrollIntoView(true);", name_cell)
                        driver.execute_script("arguments[0].click();", name_cell)
            
            self.logger.info(
                f"✓ Clic realizado en la fila seleccionada (Nombre='{search_name}', "
                f"Fecha de creación={created_at_text})"
            )
            time.sleep(0.5)
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Error al buscar y hacer clic en '{search_name}': {e}")
            return False
    
    def _create_folder(self, folder_name: str) -> bool:
        """
        Crea una carpeta con el nombre especificado dentro de la carpeta actual.
        
        Args:
            folder_name: Nombre de la carpeta a crear
            
        Returns:
            True si se creó exitosamente, False en caso contrario
        """
        self.logger.info(f"Creando carpeta '{folder_name}'...")
        
        driver = self.dashboard_page.driver
        wait = WebDriverWait(driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        try:
            # Botón "Crear carpeta"
            create_folder_btn = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    self.config.SELECTORS["create_folder_button_css"]
                ))
            )
            create_folder_btn.click()
            self.logger.debug("✓ Clic realizado en botón 'Crear Carpeta'")
            
            time.sleep(0.5)
            
            # Input "Nombre de carpeta"
            folder_input = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    self.config.SELECTORS["folder_name_input_css"]
                ))
            )
            
            folder_input.click()
            folder_input.clear()
            folder_input.send_keys(folder_name)
            self.logger.debug(f"✓ Nombre '{folder_name}' ingresado en el campo")
            
            time.sleep(0.5)
            
            # Botón "Crear" - selector según la ruta de navegación
            create_btn = None
            navigation_route = self.config.NAVIGATION_ROUTE
            
            if navigation_route == "SHARE_LIST":
                # Selector específico para SHARE_LIST usando aria-label
                try:
                    create_btn = wait.until(
                        EC.element_to_be_clickable((
                            By.CSS_SELECTOR,
                            self.config.SELECTORS["save_folder_button_share_list_css"]
                        ))
                    )
                    self.logger.debug("Botón encontrado con selector CSS para SHARE_LIST (aria-label='Crear')")
                except:
                    try:
                        create_btn = wait.until(
                            EC.element_to_be_clickable((
                                By.XPATH,
                                self.config.SELECTORS["save_folder_button_share_list_xpath"]
                            ))
                        )
                        self.logger.debug("Botón encontrado con XPath para SHARE_LIST (aria-label='Crear')")
                    except:
                        pass
            else:
                # Selectores para CAMPAIGNS (lógica original que funciona perfectamente)
                try:
                    create_btn = wait.until(
                        EC.element_to_be_clickable((By.XPATH, self.config.SELECTORS["save_folder_button_xpath"]))
                    )
                    self.logger.debug("Botón encontrado con XPath específico para CAMPAIGNS")
                except:
                    # Fallback: intentar con selectores CSS alternativos para CAMPAIGNS
                    save_selectors = [
                        "oj-c-button[data-action-id='Save'] button",
                        "oj-c-button[data-action-id='Create'] button"
                    ]
                    
                    for selector in save_selectors:
                        try:
                            create_btn = wait.until(
                                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                            )
                            self.logger.debug(f"Botón encontrado con selector CSS para CAMPAIGNS: {selector}")
                            break
                        except:
                            continue
            
            if not create_btn:
                raise Exception(f"No se pudo encontrar el botón 'Crear' con ningún selector para {navigation_route}")
            
            create_btn.click()
            self.logger.info(f"✓ Carpeta '{folder_name}' creada correctamente")
            
            # Esperar a que se cierre el drawer/modal
            time.sleep(1)
            
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Error al crear carpeta '{folder_name}': {e}")
            return False
    
    def _create_month_folders(self) -> dict:
        """
        Crea las carpetas de enero a diciembre dentro de la carpeta actual.
        
        Returns:
            Diccionario con estadísticas: {'total': int, 'creadas': int, 'fallidas': int}
        """
        stats = {
            'total': len(MONTH_FOLDERS),
            'creadas': 0,
            'fallidas': 0
        }
        
        self.logger.info(f"Iniciando creación de {stats['total']} carpetas de meses...")
        
        for month_name in MONTH_FOLDERS:
            if self._create_folder(month_name):
                stats['creadas'] += 1
            else:
                stats['fallidas'] += 1
        
        self.logger.info("=" * 60)
        self.logger.info(f"Resumen de creación de carpetas de meses:")
        self.logger.info(f"  • Total a crear: {stats['total']}")
        self.logger.info(f"  • Creadas exitosamente: {stats['creadas']}")
        self.logger.info(f"  • Fallidas: {stats['fallidas']}")
        self.logger.info("=" * 60)
        
        return stats
    
    def execute(self, folder_contents=None, folder_name=None):
        """
        Ejecuta la lógica del Módulo 2: Creación de carpetas por meses.
        
        Proceso:
        1. Busca por nombre exacto en la columna "Nombre"
        2. Si hay múltiples coincidencias, elige la de fecha más reciente
        3. Entra a esa carpeta
        4. Crea 12 subcarpetas: 01 | Enero ... 12 | Diciembre
        
        Args:
            folder_contents: Lista opcional con el contenido de la carpeta leída (no usado)
            folder_name: Nombre de la carpeta a buscar (debe ser el texto de búsqueda configurado)
        """
        # ============================================
        # INICIANDO MODULO 2
        # ============================================
        self.logger.info("=" * 50)
        self.logger.info("Iniciando modulo 2")
        self.logger.info("=" * 50)
        
        # Obtener el nombre de búsqueda desde la configuración
        search_name = self.config.CAMPAIGNS_SEARCH_TEXT
        
        if not search_name:
            self.logger.error("No se configuró el nombre de búsqueda (CAMPAIGNS_SEARCH_TEXT)")
            self.logger.info("=" * 50)
            self.logger.info("Fin del modulo 2")
            self.logger.info("=" * 50)
            return
        
        # Paso 1: Buscar por nombre y entrar a la carpeta (resolviendo caso atípico por fecha de creación)
        self.logger.info("")
        self.logger.info("-" * 50)
        self.logger.info("Buscando carpeta por nombre y resolviendo caso atípico por Fecha de creación")
        self.logger.info("-" * 50)
        
        if not self._click_row_by_name_preferring_latest_created_at(search_name):
            self.logger.error(f"✗ No se pudo encontrar o entrar a la carpeta '{search_name}'")
            self.logger.info("=" * 50)
            self.logger.info("Fin del modulo 2")
            self.logger.info("=" * 50)
            return
        
        self.logger.info(f"✓ Entrada exitosa a la carpeta '{search_name}'")
        
        # Esperar a que la tabla se cargue después de entrar
        time.sleep(1)
        
        # Paso 2: Crear carpetas de enero a diciembre
        self.logger.info("")
        self.logger.info("-" * 50)
        self.logger.info("Creando carpetas de meses (enero a diciembre)")
        self.logger.info("-" * 50)
        
        stats = self._create_month_folders()
        
        # ============================================
        # FIN DEL MODULO 2
        # ============================================
        self.logger.info("")
        self.logger.info("=" * 50)
        self.logger.info("Fin del modulo 2")
        self.logger.info("=" * 50)
