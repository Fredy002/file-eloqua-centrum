"""
Módulo 1: Creación de carpetas por copia del listado
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from .module_base import BaseModule


class Module1(BaseModule):
    """
    Módulo 1: Creación de carpetas por copia del listado
    """
    
    def _read_folder_contents(self, folder_name: str) -> list:
        """
        Lee la nueva tabla que aparece después de hacer clic en una carpeta y muestra los nombres.
        
        Args:
            folder_name: Nombre de la carpeta sobre la que se hizo clic
            
        Returns:
            Lista de nombres encontrados en la columna "Nombre"
        """
        self.logger.info(f"Leyendo contenido de la carpeta '{folder_name}'...")
        
        driver = self.dashboard_page.driver
        wait = WebDriverWait(driver, self.config.ELEMENT_WAIT_TIMEOUT)
        quick_wait = WebDriverWait(driver, self.config.QUICK_WAIT_TIMEOUT)
        
        try:
            # Esperar a que la nueva tabla esté cargada
            table_body = None
            try:
                table_body = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_css"]))
                )
            except:
                table_body = wait.until(
                    EC.presence_of_element_located((By.XPATH, self.config.SELECTORS["campaigns_table_xpath"]))
                )
            
            # Esperar a que haya al menos una fila cargada
            try:
                quick_wait.until(
                    lambda d: len(table_body.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])) > 0
                )
            except:
                pass
            
            # Obtener todas las filas de la nueva tabla
            try:
                rows = table_body.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])
            except:
                rows = table_body.find_elements(By.TAG_NAME, "tr")
            
            programas = []
            
            for row in rows:
                try:
                    # Solo celdas de datos (ignora gutter y checkbox)
                    data_cells = row.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_data_cell_css"])
                    if not data_cells:
                        continue
                    
                    # La PRIMERA celda de datos = columna "Nombre"
                    name_cell = data_cells[0]
                    
                    # Normalmente el texto está en el <a class="elj-name-icon-text">
                    name_text = None
                    try:
                        name_link = name_cell.find_element(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_name_link_css"])
                        name_text = name_link.text.strip()
                    except:
                        name_text = name_cell.text.strip()
                    
                    if name_text:
                        programas.append(name_text)
                        
                except Exception as e:
                    self.logger.debug(f"Error al procesar fila: {e}")
                    continue
            
            # Mostrar resultados
            if programas:
                self.logger.info("=" * 60)
                self.logger.info(f"Carpetas / programas encontrados dentro de '{folder_name}':")
                self.logger.info("=" * 60)
                for nombre in programas:
                    self.logger.info(f"  • {nombre}")
                self.logger.info("=" * 60)
                self.logger.info(f"Total: {len(programas)} elemento(s) encontrado(s)")
            else:
                self.logger.warning(f"No se encontraron elementos en la carpeta '{folder_name}'")
            
            return programas
            
        except Exception as e:
            self.logger.error(f"✗ Error al leer el contenido de la carpeta '{folder_name}': {e}")
            return []
    
    def _select_and_enter_folder_from_table(self, folder_name: str) -> bool:
        """
        Selecciona y entra a una carpeta directamente desde la tabla actual (sin usar el buscador).
        
        Args:
            folder_name: Nombre exacto de la carpeta a seleccionar y entrar
            
        Returns:
            True si se encontró y entró exitosamente, False en caso contrario
        """
        self.logger.info(f"Seleccionando la carpeta '{folder_name}' desde la tabla actual...")
        
        # Buscar el nombre exacto en la tabla actual y hacer clic directamente
        return self._find_and_click_exact_name(folder_name)
    
    def _find_and_click_exact_name(self, search_text: str) -> bool:
        """
        Busca el nombre exacto en la tabla y hace clic en él.
        
        Args:
            search_text: Texto exacto a buscar
            
        Returns:
            True si se encontró y se hizo clic exitosamente, False en caso contrario
        """
        driver = self.dashboard_page.driver
        wait = WebDriverWait(driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        try:
            # Localizar tabla
            table_body = None
            try:
                table_body = wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_css"]))
                )
            except:
                table_body = wait.until(
                    EC.presence_of_element_located((By.XPATH, self.config.SELECTORS["campaigns_table_xpath"]))
                )
            
            # Obtener todas las filas
            try:
                rows = table_body.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])
            except:
                rows = table_body.find_elements(By.TAG_NAME, "tr")
            
            search_text_normalized = search_text.strip()
            
            # Buscar coincidencia exacta
            for row in rows:
                try:
                    data_cells = row.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_data_cell_css"])
                    if not data_cells:
                        continue
                    
                    name_cell = data_cells[0]
                    name_text = name_cell.text.strip()
                    
                    if name_text == search_text_normalized:
                        # Encontrar el link si existe
                        link_element = None
                        try:
                            link_element = name_cell.find_element(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_name_link_css"])
                        except:
                            pass
                        
                        # Hacer clic con estrategias progresivas
                        clicked = False
                        if link_element:
                            try:
                                link_element.click()
                                clicked = True
                            except:
                                try:
                                    driver.execute_script("arguments[0].click();", link_element)
                                    clicked = True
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
                        
                        self.logger.info(f"✓ Clic realizado exitosamente en '{name_text}'")
                        time.sleep(0.5)
                        return True
                        
                except Exception as e:
                    self.logger.debug(f"Error al procesar fila: {e}")
                    continue
            
            self.logger.warning(f"No se encontró el nombre exacto '{search_text}' en la tabla")
            return False
            
        except Exception as e:
            self.logger.error(f"✗ Error al buscar y hacer clic en '{search_text}': {e}")
            return False
    
    def _create_subfolder(self, folder_name: str) -> bool:
        """
        Crea una subcarpeta dentro de la carpeta actual.
        
        Args:
            folder_name: Nombre de la subcarpeta a crear
            
        Returns:
            True si se creó exitosamente, False en caso contrario
        """
        self.logger.info(f"Creando subcarpeta '{folder_name}'...")
        
        driver = self.dashboard_page.driver
        wait = WebDriverWait(driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        try:
            # 1. Clic en el botón "CREAR CARPETA"
            create_folder_btn = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    self.config.SELECTORS["create_folder_button_css"]
                ))
            )
            create_folder_btn.click()
            self.logger.debug("✓ Clic realizado en botón 'Crear Carpeta'")
            
            time.sleep(0.5)
            
            # 2. Esperar y llenar el input del nombre de carpeta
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
            
            # 3. Clic en el botón "CREAR" - selector según la ruta de navegación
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
            self.logger.info(f"✓ Subcarpeta '{folder_name}' creada correctamente")
            
            # Esperar a que se cierre el drawer/modal
            time.sleep(1)
            
            return True
            
        except Exception as e:
            self.logger.error(f"✗ Error al crear subcarpeta '{folder_name}': {e}")
            return False
    
    def _create_subfolders_from_list(self, folder_list: list, exclude_name: str = None) -> dict:
        """
        Crea subcarpetas para cada nombre en la lista, excluyendo el nombre especificado.
        
        Args:
            folder_list: Lista de nombres de carpetas a crear
            exclude_name: Nombre a excluir de la lista (normalmente la carpeta principal)
            
        Returns:
            Diccionario con estadísticas: {'total': int, 'creadas': int, 'fallidas': int, 'excluidas': int}
        """
        if exclude_name:
            folder_list = [name for name in folder_list if name.strip() != exclude_name.strip()]
        
        stats = {
            'total': len(folder_list),
            'creadas': 0,
            'fallidas': 0,
            'excluidas': len([name for name in (folder_list if not exclude_name else []) if name.strip() == exclude_name.strip()]) if exclude_name else 0
        }
        
        if stats['total'] == 0:
            self.logger.info("No hay subcarpetas para crear (todas fueron excluidas o la lista está vacía)")
            return stats
        
        self.logger.info(f"Iniciando creación de {stats['total']} subcarpeta(s)...")
        
        for folder_name in folder_list:
            if self._create_subfolder(folder_name):
                stats['creadas'] += 1
            else:
                stats['fallidas'] += 1
        
        self.logger.info("=" * 60)
        self.logger.info(f"Resumen de creación de subcarpetas:")
        self.logger.info(f"  • Total a crear: {stats['total']}")
        self.logger.info(f"  • Creadas exitosamente: {stats['creadas']}")
        self.logger.info(f"  • Fallidas: {stats['fallidas']}")
        if exclude_name:
            self.logger.info(f"  • Excluidas (carpeta principal): 1")
        self.logger.info("=" * 60)
        
        return stats
    
    def execute(self, folder_contents=None, folder_name=None):
        """
        Ejecuta la lógica del Módulo 1: Creación de carpetas por copia del listado.
        
        Proceso:
        1. Lee y mapea el listado de elementos en la carpeta actual
        2. Busca y entra a la carpeta principal recién creada
        3. Crea subcarpetas para cada nombre del listado (excluyendo la carpeta principal)
        
        Args:
            folder_contents: Lista opcional con el contenido de la carpeta leída (no usado, se lee directamente)
            folder_name: Nombre de la carpeta sobre la que se hizo clic (carpeta padre)
        """
        # ============================================
        # INICIANDO MODULO 1
        # ============================================
        self.logger.info("=" * 50)
        self.logger.info("Iniciando modulo 1")
        self.logger.info("=" * 50)
        
        # Paso 1: Leer y mapear el listado de elementos
        folder_name_display = folder_name if folder_name else "carpeta actual"
        contents = self._read_folder_contents(folder_name_display)
        
        if not contents:
            self.logger.warning("No se encontraron elementos para procesar")
            self.logger.info("=" * 50)
            self.logger.info("Fin del modulo 1")
            self.logger.info("=" * 50)
            return
        
        # Obtener el nombre de la carpeta principal (la última creada, que debería ser NEW_FOLDER_NAME)
        main_folder_name = self.config.NEW_FOLDER_NAME
        
        # Paso 2: Seleccionar y entrar a la carpeta principal desde la tabla actual
        self.logger.info("")
        self.logger.info("-" * 50)
        self.logger.info("TAREA 1: Entrando a la carpeta principal")
        self.logger.info("-" * 50)
        
        if not self._select_and_enter_folder_from_table(main_folder_name):
            self.logger.error(f"✗ No se pudo encontrar o entrar a la carpeta principal '{main_folder_name}' en la tabla actual")
            self.logger.info("=" * 50)
            self.logger.info("Fin del modulo 1")
            self.logger.info("=" * 50)
            return
        
        self.logger.info(f"✓ Entrada exitosa a la carpeta principal '{main_folder_name}'")
        
        # Esperar a que la tabla se cargue después de entrar
        time.sleep(1)
        
        # Paso 3: Crear subcarpetas para cada nombre del listado
        self.logger.info("")
        self.logger.info("-" * 50)
        self.logger.info("TAREA 2: Creando subcarpetas desde el listado")
        self.logger.info("-" * 50)
        
        stats = self._create_subfolders_from_list(contents, exclude_name=main_folder_name)
        
        # ============================================
        # FIN DEL MODULO 1
        # ============================================
        self.logger.info("")
        self.logger.info("=" * 50)
        self.logger.info("Fin del modulo 1")
        self.logger.info("=" * 50)
