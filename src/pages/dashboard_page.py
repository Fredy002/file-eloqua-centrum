"""
Maneja las operaciones de navegación en el dashboard
"""
import time
from src.core.base_page import BasePage
from src.core.browser_manager import BrowserManager
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DashboardPage(BasePage):
    """Maneja las operaciones de navegación en el dashboard"""
    
    def open_hamburger_menu(self) -> bool:
        """Abre el menú hamburguesa"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_menu"],
            "menú hamburguesa"
        )
        if result:
            logger.info("✓ Menú hamburguesa abierto correctamente")
        return result
    
    def navigate_to_orchestration(self) -> bool:
        """Navega a la sección de Orchestration"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_orchestration"],
            "Orchestration"
        )
        if result:
            logger.info("✓ Navegación a Orchestration completada")
        return result
    
    def navigate_to_campaigns(self) -> bool:
        """Navega a Campaigns dentro de Orchestration"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_orchestration_campaigns"],
            "Campaigns"
        )
        if result:
            logger.info("✓ Navegación a Campaigns completada")
        return result
    
    def navigate_to_audience(self) -> bool:
        """Navega a la sección de Audience"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_audience"],
            "Audience"
        )
        if result:
            logger.info("✓ Navegación a Audience completada")
        return result
    
    def navigate_to_audience_tools(self) -> bool:
        """Navega a Audience Tools dentro de Audience"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_audience_tools"],
            "Audience Tools"
        )
        if result:
            logger.info("✓ Navegación a Audience Tools completada")
        return result
    
    def navigate_to_contact_lists(self) -> bool:
        """Navega a Contact Lists dentro de Audience Tools"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_audience_tools_contactLists"],
            "Contact Lists"
        )
        if result:
            logger.info("✓ Navegación a Contact Lists completada")
        return result
    
    def click_first_audience_tools_item(self) -> bool:
        """Hace clic en el primer elemento de Audience Tools (para retroceso)"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_audience_tools_first_item"],
            "primer elemento de Audience Tools",
            silent=True
        )
        if result:
            logger.info("✓ Regreso al primer elemento de Audience Tools completado")
        return result
    
    def click_first_audience_item(self) -> bool:
        """Hace clic en el primer elemento de Audience (para retroceso)"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_audience_first_item"],
            "primer elemento de Audience",
            silent=True
        )
        if result:
            logger.info("✓ Regreso al primer elemento de Audience completado")
        return result
    
    def navigate_to_share_list(self) -> bool:
        """Navega a Share List (Contact Lists) - completa la navegación"""
        if not self.navigate_to_audience():
            return False
        
        time.sleep(0.5)
        
        if not self.navigate_to_audience_tools():
            return False
        
        time.sleep(0.5)
        
        if not self.navigate_to_contact_lists():
            return False
        
        return True
    
    def click_first_orchestration_item(self) -> bool:
        """Hace clic en el primer elemento de la lista de Orchestration (opcional)"""
        result = self.click_element(
            self.config.SELECTORS["hamburger_orchestration_first_item"],
            "primer elemento de Orchestration",
            silent=True
        )
        if result:
            logger.info("✓ Regreso al primer elemento de Orchestration completado")
        return result
    
    def click_anywhere_except_div(self) -> bool:
        """Hace clic en cualquier lugar excepto en el div excluido"""
        result = self.click_anywhere_except(
            self.config.SELECTORS["excluded_div"],
            "div excluido"
        )
        if result:
            logger.info("✓ Clic fuera del div excluido completado")
        return result
    
    def search_in_table(self, search_text: str, section_name: str = "tabla") -> bool:
        """Busca texto en el buscador de la tabla usando selectores estables de Oracle JET
        
        Args:
            search_text: Texto a buscar
            section_name: Nombre de la sección para logging (ej: "Campaigns", "Share List")
        
        Returns:
            True si la búsqueda y ejecución de módulos fue exitosa, False en caso contrario
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        logger.info(f"Buscando '{search_text}' en {section_name}...")
        
        wait = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
        quick_wait = WebDriverWait(self.driver, self.config.QUICK_WAIT_TIMEOUT)
        search_field = None
        
        # Cambiar a iframe si existe (módulos de Eloqua suelen estar en iframes)
        try:
            iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
            if iframes:
                self.driver.switch_to.frame(iframes[0])
                logger.debug("Cambiado al contexto de iframe")
        except Exception as e:
            logger.debug(f"Continuando en contexto principal: {str(e)[:50]}")
        
        try:
            # Buscar campo con estrategias progresivas: CSS (rápido) -> XPath -> fallback
            try:
                search_field = quick_wait.until(
                    EC.element_to_be_clickable((
                        By.CSS_SELECTOR,
                        self.config.SELECTORS["campaigns_search_input_css"]
                    ))
                )
            except:
                try:
                    search_field = quick_wait.until(
                        EC.element_to_be_clickable((
                            By.XPATH,
                            self.config.SELECTORS["campaigns_search_input_xpath"]
                        ))
                    )
                except:
                    search_field = wait.until(
                        EC.element_to_be_clickable((
                            By.XPATH,
                            self.config.SELECTORS["campaigns_search_input_fallback"]
                        ))
                    )
            
            if not search_field:
                logger.error("No se pudo encontrar el campo de búsqueda")
                return False
            
            if not search_field.is_displayed():
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", search_field)
                wait.until(EC.visibility_of(search_field))
            
            search_field.click()
            search_field.clear()
            search_field.send_keys(search_text)
            logger.info(f"✓ Texto '{search_text}' ingresado en el buscador")
            
            # Verificar e intentar corregir si el texto no se ingresó correctamente
            try:
                entered_value = search_field.get_attribute('value')
                if entered_value != search_text:
                    logger.debug(f"Reintentando ingreso de texto (valor actual: '{entered_value}')")
                    search_field.clear()
                    search_field.send_keys(search_text)
            except:
                pass
            
            # Ejecutar búsqueda presionando Enter
            from selenium.webdriver.common.keys import Keys
            try:
                search_field.send_keys(Keys.RETURN)
            except:
                self.driver.execute_script("arguments[0].dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', keyCode: 13}));", search_field)
            
            # Esperar a que los resultados se carguen en la tabla
            try:
                quick_wait.until(
                    lambda d: len(self.driver.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])) > 0
                )
                logger.info("✓ Búsqueda ejecutada, resultados cargados")
            except:
                time.sleep(self.config.SEARCH_PROCESSING_DELAY)
                logger.debug("Esperando procesamiento de resultados...")
            
            try:
                return self.find_exact_name_in_table(search_text)
            except Exception as e:
                logger.error(f"Error al buscar en la tabla: {e}")
                # Diagnóstico: verificar estado de la tabla
                try:
                    from selenium.webdriver.common.by import By
                    table_exists = self.driver.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_css"])
                    if not table_exists:
                        logger.error("La tabla no se encontró después de la búsqueda")
                    else:
                        logger.info("La tabla existe, pero hubo un error al buscar el nombre")
                except:
                    pass
                raise
                
        except Exception as e:
            logger.warning(f"Error al escribir en el buscador: {e}")
            return False
        finally:
            # Restaurar contexto principal después de trabajar con iframe
            try:
                self.driver.switch_to.default_content()
            except:
                pass
    
    def search_in_campaigns(self, search_text: str) -> bool:
        """Busca texto en el buscador de Campaigns (wrapper para compatibilidad)"""
        return self.search_in_table(search_text, section_name="Campaigns")
    
    def find_exact_name_in_table(self, search_text: str) -> bool:
        """Busca el nombre exacto en la columna "Nombre" de la tabla (genérico para Campaigns, Share List, etc.)
        
        Args:
            search_text: Texto exacto a buscar
            
        Returns:
            True si encuentra exactamente 1 coincidencia y ejecuta módulos, False en caso contrario
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        logger.info(f"Buscando el nombre exacto '{search_text}' en la columna 'Nombre' de la tabla...")
        
        wait = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        try:
            # Localizar tabla con estrategias: CSS selector -> XPath fallback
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
            quick_wait = WebDriverWait(self.driver, self.config.QUICK_WAIT_TIMEOUT)
            try:
                quick_wait.until(lambda d: len(table_body.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])) > 0)
            except:
                pass
            
            # Obtener todas las filas de la tabla
            try:
                rows = table_body.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"])
            except:
                rows = table_body.find_elements(By.TAG_NAME, "tr")
            
            logger.info(f"Analizando {len(rows)} fila(s) en la tabla...")
            
            if len(rows) == 0:
                logger.warning("No se encontraron filas en la tabla")
                return False
            
            # Buscar coincidencias exactas en la columna "Nombre" (primera celda de datos)
            exact_matches = []
            search_text_normalized = search_text.strip()
            
            for i, row in enumerate(rows):
                try:
                    # Obtener celdas de datos (ignora columnas de gutter/checkbox)
                    try:
                        data_cells = row.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_data_cell_css"])
                    except:
                        data_cells = row.find_elements(By.TAG_NAME, "td")
                    
                    if not data_cells:
                        continue
                    
                    name_cell = data_cells[0]
                    name_text = name_cell.text.strip()
                    
                    # Comparación exacta (case-sensitive, sin espacios extra)
                    if name_text == search_text_normalized:
                        link_element = None
                        try:
                            link_element = name_cell.find_element(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_name_link_css"])
                        except:
                            pass
                        
                        exact_matches.append({
                            'row_index': i + 1,
                            'text': name_text,
                            'row_element': row,
                            'cell_element': name_cell,
                            'link_element': link_element
                        })
                        logger.debug(f"Coincidencia exacta encontrada en fila {i + 1}: '{name_text}'")
                        
                except Exception as e:
                    logger.debug(f"Error al procesar fila {i + 1}: {e}")
                    continue
            
            match_count = len(exact_matches)
            
            if match_count == 0:
                logger.warning(f"No se encontró ninguna coincidencia exacta para '{search_text}' en la columna 'Nombre'")
                return False
            elif match_count == 1:
                match = exact_matches[0]
                logger.info(f"✓ Coincidencia exacta encontrada: '{match['text']}' (fila {match['row_index']})")
                
                # Hacer clic en el nombre encontrado con estrategias progresivas
                try:
                    cell_element = match['cell_element']
                    link_element = match['link_element']
                    
                    if not cell_element.is_displayed():
                        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", cell_element)
                        wait.until(EC.visibility_of(cell_element))
                    
                    # Estrategias de clic: link -> celda -> fila -> JavaScript
                    clicked = False
                    if link_element:
                        try:
                            link_element.click()
                            clicked = True
                        except:
                            try:
                                self.driver.execute_script("arguments[0].click();", link_element)
                                clicked = True
                            except:
                                pass
                    
                    if not clicked:
                        try:
                            cell_element.click()
                        except:
                            try:
                                match['row_element'].click()
                            except:
                                self.driver.execute_script("arguments[0].scrollIntoView(true);", cell_element)
                                self.driver.execute_script("arguments[0].click();", cell_element)
                    
                    logger.info(f"✓ Clic realizado exitosamente en '{match['text']}'")
                    time.sleep(0.5)
                    
                    # Crear nueva carpeta primero (si falla, se detiene todo el proceso)
                    try:
                        self.create_folder()
                    except Exception as e:
                        logger.error(f"✗ Error crítico: No se pudo crear la carpeta. Deteniendo proceso.")
                        raise  # Re-lanzar la excepción para detener todo
                    
                    # Ejecutar módulo configurado en .env (si está definido)
                    # El módulo se encargará de leer y mapear el contenido de la tabla
                    logger.info(f"Verificando módulo configurado: MODULO={self.config.MODULO}")
                    if self.config.MODULO:
                        logger.info(f"Ejecutando módulo {self.config.MODULO}...")
                        try:
                            from src.modules.module_handler import ModuleHandler
                            result = ModuleHandler.execute_module(
                                module_number=self.config.MODULO,
                                config=self.config,
                                dashboard_page=self,
                                folder_contents=None,  # El módulo leerá directamente
                                folder_name=match['text']
                            )
                            if result:
                                logger.info(f"✓ Módulo {self.config.MODULO} completado")
                            else:
                                logger.warning(f"⚠ Módulo {self.config.MODULO} no se ejecutó correctamente")
                        except Exception as e:
                            logger.error(f"✗ Error al ejecutar módulo {self.config.MODULO}: {e}", exc_info=True)
                    else:
                        logger.info("No se configuró ningún módulo en .env (MODULO no está definido)")
                    
                    return True
                    
                except Exception as e:
                    logger.warning(f"Error al hacer clic en el nombre encontrado: {e}")
                    return False
            else:
                # Múltiples coincidencias: caso atípico
                logger.warning(f"CASO ATÍPICO: Encontrado {match_count} cantidades con el mismo nombre '{search_text}'")
                logger.warning(f"Coincidencias encontradas en filas: {[m['row_index'] for m in exact_matches]}")
                
                # Si el módulo es 2, permitir que el módulo maneje el caso atípico
                if self.config.MODULO == 2:
                    logger.info("Módulo 2 detectado: el módulo manejará el caso atípico por fecha")
                    # No hacer clic aquí, el módulo 2 lo hará
                    # Pero necesitamos ejecutar el módulo sin crear carpeta primero
                    logger.info(f"Verificando módulo configurado: MODULO={self.config.MODULO}")
                    if self.config.MODULO:
                        logger.info(f"Ejecutando módulo {self.config.MODULO}...")
                        try:
                            from src.modules.module_handler import ModuleHandler
                            result = ModuleHandler.execute_module(
                                module_number=self.config.MODULO,
                                config=self.config,
                                dashboard_page=self,
                                folder_contents=None,
                                folder_name=search_text
                            )
                            if result:
                                logger.info(f"✓ Módulo {self.config.MODULO} completado")
                            else:
                                logger.warning(f"⚠ Módulo {self.config.MODULO} no se ejecutó correctamente")
                        except Exception as e:
                            logger.error(f"✗ Error al ejecutar módulo {self.config.MODULO}: {e}", exc_info=True)
                    return True
                else:
                    # Para otros módulos, lanzar error como antes
                    raise Exception(f"CASO ATÍPICO: Encontrado {match_count} cantidades con el mismo nombre '{search_text}'")
                
        except Exception as e:
            if "CASO ATÍPICO" in str(e):
                raise
            error_msg = str(e) if str(e) else "Error desconocido"
            logger.error(f"Error al buscar en la tabla: {error_msg}")
            
            # Diagnóstico: verificar estado de la tabla
            try:
                from selenium.webdriver.common.by import By
                table_exists = self.driver.find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_css"])
                if table_exists:
                    rows_count = len(table_exists[0].find_elements(By.CSS_SELECTOR, self.config.SELECTORS["campaigns_table_row_css"]))
                    logger.info(f"Diagnóstico: Tabla encontrada con {rows_count} filas")
                else:
                    logger.warning("Diagnóstico: La tabla no se encontró")
            except Exception as diag_error:
                logger.debug(f"Error en diagnóstico: {diag_error}")
            
            return False
    
    def read_folder_contents(self, folder_name: str) -> list:
        """Lee la nueva tabla que aparece después de hacer clic en una carpeta y muestra los nombres
        
        Args:
            folder_name: Nombre de la carpeta sobre la que se hizo clic
            
        Returns:
            Lista de nombres encontrados en la columna "Nombre"
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        logger.info(f"Leyendo contenido de la carpeta '{folder_name}'...")
        
        wait = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
        quick_wait = WebDriverWait(self.driver, self.config.QUICK_WAIT_TIMEOUT)
        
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
                    logger.debug(f"Error al procesar fila: {e}")
                    continue
            
            # Mostrar resultados
            if programas:
                logger.info("=" * 60)
                logger.info(f"Carpetas / programas encontrados dentro de '{folder_name}':")
                logger.info("=" * 60)
                for nombre in programas:
                    logger.info(f"  • {nombre}")
                logger.info("=" * 60)
                logger.info(f"Total: {len(programas)} elemento(s) encontrado(s)")
            else:
                logger.warning(f"No se encontraron elementos dentro de '{folder_name}'")
            
            return programas
            
        except Exception as e:
            logger.error(f"Error al leer el contenido de la carpeta '{folder_name}': {e}")
            return []
    
    def create_folder(self, folder_name: str = None) -> bool:
        """Crea una nueva carpeta dentro de la carpeta actual
        
        Args:
            folder_name: Nombre de la carpeta a crear. Si es None, usa el valor de configuración
            
        Returns:
            True si la carpeta se creó exitosamente
            
        Raises:
            Exception: Si falla la creación de la carpeta, lanza excepción para detener el proceso
        """
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        
        folder_name = folder_name or self.config.NEW_FOLDER_NAME
        logger.info(f"Creando carpeta '{folder_name}'...")
        
        wait = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        try:
            # 1. Clic en el botón "CREAR CARPETA"
            logger.info("Buscando botón 'Crear Carpeta'...")
            create_folder_btn = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    self.config.SELECTORS["create_folder_button_css"]
                ))
            )
            create_folder_btn.click()
            logger.info("✓ Clic realizado en botón 'Crear Carpeta'")
            
            time.sleep(0.5)
            
            # 2. Esperar y llenar el input del nombre de carpeta
            logger.info("Buscando campo de nombre de carpeta...")
            folder_input = wait.until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    self.config.SELECTORS["folder_name_input_css"]
                ))
            )
            
            folder_input.click()
            folder_input.clear()
            folder_input.send_keys(folder_name)
            logger.info(f"✓ Nombre '{folder_name}' ingresado en el campo")
            
            time.sleep(0.5)
            
            # 3. Clic en el botón "CREAR" - selector según la ruta de navegación
            logger.info("Buscando botón 'Crear'...")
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
                    logger.debug("Botón encontrado con selector CSS para SHARE_LIST (aria-label='Crear')")
                except:
                    try:
                        create_btn = wait.until(
                            EC.element_to_be_clickable((
                                By.XPATH,
                                self.config.SELECTORS["save_folder_button_share_list_xpath"]
                            ))
                        )
                        logger.debug("Botón encontrado con XPath para SHARE_LIST (aria-label='Crear')")
                    except:
                        pass
            else:
                # Selectores para CAMPAIGNS (lógica original que funciona perfectamente)
                try:
                    create_btn = wait.until(
                        EC.element_to_be_clickable((By.XPATH, self.config.SELECTORS["save_folder_button_xpath"]))
                    )
                    logger.debug("Botón encontrado con XPath específico para CAMPAIGNS")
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
                            logger.debug(f"Botón encontrado con selector CSS para CAMPAIGNS: {selector}")
                            break
                        except:
                            continue
            
            if not create_btn:
                error_msg = f"No se pudo encontrar el botón 'Crear' con ningún selector para {navigation_route}. El proceso se detendrá."
                logger.error(f"✗ {error_msg}")
                raise Exception(error_msg)
            
            create_btn.click()
            logger.info("✓ Clic realizado en botón 'Crear'")
            
            # Esperar a que se cierre el drawer/modal
            time.sleep(1)
            
            logger.info(f"✓ Carpeta '{folder_name}' creada correctamente")
            return True
            
        except Exception as e:
            error_msg = f"Error crítico al crear la carpeta '{folder_name}': {e}"
            logger.error(f"✗ {error_msg}")
            logger.error("El proceso se detendrá debido a este error crítico.")
            # Lanzar excepción para detener todo el proceso
            raise Exception(error_msg)
    
    def navigate_menu(self) -> bool:
        """Ejecuta la secuencia completa de navegación del menú según NAVIGATION_ROUTE configurado"""
        logger.info("=" * 60)
        logger.info("Iniciando navegación del menú...")
        logger.info(f"Ruta configurada: {self.config.NAVIGATION_ROUTE}")
        logger.info("=" * 60)
        
        time.sleep(self.config.MENU_WAIT_DELAY)
        
        if not self.open_hamburger_menu():
            logger.error("✗ Fallo: No se pudo abrir el menú hamburguesa")
            return False
        
        time.sleep(0.5)
        
        # Navegar según la ruta configurada en NAVIGATION_ROUTE
        navigation_route = self.config.NAVIGATION_ROUTE
        
        if navigation_route == "CAMPAIGNS":
            return self._navigate_campaigns_route()
        elif navigation_route == "SHARE_LIST":
            return self._navigate_share_list_route()
        else:
            logger.error(f"✗ Ruta de navegación desconocida: {navigation_route}")
            logger.error("Rutas disponibles: CAMPAIGNS, SHARE_LIST")
            return False
    
    def _navigate_campaigns_route(self) -> bool:
        """Navega a la ruta de Campaigns (proceso completo actual)"""
        if not self.navigate_to_orchestration():
            logger.error("✗ Fallo: No se pudo navegar a Orchestration")
            return False
        
        time.sleep(0.5)
        
        if not self.navigate_to_campaigns():
            logger.error("✗ Fallo: No se pudo navegar a Campaigns")
            return False
        
        time.sleep(0.5)
        
        if not self.search_in_campaigns(self.config.CAMPAIGNS_SEARCH_TEXT):
            logger.error("✗ Fallo: No se pudo realizar la búsqueda en Campaigns")
            return False
        
        # Paso opcional: regresar al primer elemento de Orchestration
        self.click_first_orchestration_item()
        
        time.sleep(0.5)
        
        if not self.click_anywhere_except_div():
            logger.error("✗ Fallo: No se pudo hacer clic fuera del div excluido")
            return False
        
        logger.info("=" * 60)
        logger.info("✓ Navegación del menú completada exitosamente")
        logger.info("=" * 60)
        return True
    
    def _navigate_share_list_route(self) -> bool:
        """Navega a la ruta de Share List (Contact Lists) y ejecuta módulos si están configurados"""
        if not self.navigate_to_share_list():
            logger.error("✗ Fallo: No se pudo navegar a Share List")
            return False
        
        time.sleep(0.5)
        
        # Buscar y ejecutar módulos (igual que con campaigns)
        if not self.search_in_table(self.config.CAMPAIGNS_SEARCH_TEXT, section_name="Share List"):
            logger.error("✗ Fallo: No se pudo realizar la búsqueda en Share List")
            return False
        
        time.sleep(0.5)
        
        # Retroceso: regresar al primer elemento de Audience Tools
        self.click_first_audience_tools_item()
        
        time.sleep(0.5)
        
        # Retroceso: regresar al primer elemento de Audience
        self.click_first_audience_item()
        
        time.sleep(0.5)
        
        # Finalmente, clic en cualquier lado (igual que con campaigns)
        if not self.click_anywhere_except_div():
            logger.error("✗ Fallo: No se pudo hacer clic fuera del div excluido")
            return False
        
        logger.info("=" * 60)
        logger.info("✓ Navegación del menú completada exitosamente")
        logger.info("=" * 60)
        return True

