"""
Clase base para todas las páginas con métodos comunes
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from src.utils.logger import setup_logger
from src.core.browser_manager import BrowserManager
from config.settings import Config

logger = setup_logger(__name__)


class BasePage:
    """Clase base para todas las páginas con métodos comunes"""
    
    def __init__(self, browser_manager: BrowserManager, config: Config):
        self.browser = browser_manager
        self.config = config
        self.driver = browser_manager.driver
        self.wait = browser_manager.wait
    
    def click_element(self, selector: str, element_name: str = "elemento", timeout: int = None, silent: bool = False) -> bool:
        """Hace clic en un elemento usando XPath con timeout adaptativo
        
        Args:
            selector: XPath del elemento
            element_name: Nombre descriptivo del elemento
            timeout: Tiempo de espera personalizado
            silent: Si es True, no registra errores (solo info de éxito)
        """
        try:
            wait_timeout = timeout or self.config.QUICK_WAIT_TIMEOUT if hasattr(self.config, 'QUICK_WAIT_TIMEOUT') else self.config.ELEMENT_WAIT_TIMEOUT
            wait = WebDriverWait(self.driver, wait_timeout)
            
            element = wait.until(
                EC.element_to_be_clickable((By.XPATH, selector))
            )
            element.click()
            
            if not silent:
                logger.debug(f"Clic realizado en {element_name}")
            return True
        except TimeoutException:
            # Fallback: intentar con timeout extendido si falló con timeout rápido
            if wait_timeout < self.config.ELEMENT_WAIT_TIMEOUT:
                try:
                    wait_long = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
                    element = wait_long.until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    element.click()
                    if not silent:
                        logger.debug(f"Clic realizado en {element_name} (con timeout extendido)")
                    return True
                except:
                    pass
            
            if not silent:
                logger.debug(f"No se pudo encontrar {element_name}")
            return False
        except Exception as e:
            if not silent:
                logger.debug(f"Error al hacer clic en {element_name}: {str(e)[:50]}")
            return False
    
    def wait_for_element(self, selector: str, element_name: str = "elemento", timeout: int = None):
        """Espera a que un elemento esté presente"""
        try:
            wait_timeout = timeout or self.config.ELEMENT_WAIT_TIMEOUT
            wait = WebDriverWait(self.driver, wait_timeout)
            
            element = wait.until(
                EC.presence_of_element_located((By.XPATH, selector))
            )
            logger.info(f"{element_name} encontrado")
            return element
        except TimeoutException:
            logger.error(f"No se pudo encontrar {element_name}")
            return None
    
    def fill_field(self, field_name: str, value: str, selector: str) -> bool:
        """Llena un campo de formulario"""
        try:
            logger.info(f"Llenando campo {field_name}...")
            field = self.wait.until(
                EC.presence_of_element_located((By.XPATH, selector))
            )
            field.clear()
            field.send_keys(value)
            logger.info(f"Campo {field_name} llenado correctamente")
            return True
        except TimeoutException:
            logger.error(f"No se pudo encontrar el campo {field_name}")
            return False
        except Exception as e:
            logger.error(f"Error al llenar el campo {field_name}: {e}")
            return False
    
    def click_anywhere_except(self, excluded_selector: str, excluded_name: str = "elemento excluido") -> bool:
        """Hace clic en cualquier lugar visible excepto en el elemento especificado"""
        try:
            # Detectar posición del elemento excluido si existe
            excluded_location = None
            try:
                excluded_element = self.driver.find_element(By.XPATH, excluded_selector)
                excluded_location = excluded_element.location
                logger.debug(f"Elemento excluido encontrado, evitando su posición")
            except NoSuchElementException:
                logger.debug(f"Elemento excluido no encontrado, procediendo con clic normal")
            
            try:
                body = self.driver.find_element(By.TAG_NAME, "body")
                
                if excluded_location:
                    # Clic en posición segura (esquina superior izquierda) evitando el elemento excluido
                    actions = ActionChains(self.driver)
                    actions.move_by_offset(10, 10).click().perform()
                    logger.info(f"✓ Clic realizado exitosamente evitando {excluded_name}")
                else:
                    body.click()
                    logger.info("✓ Clic realizado exitosamente")
                
                return True
            except Exception as e:
                # Fallback automático: clic con JavaScript (común cuando el body tiene tamaño cero)
                logger.debug(f"Intento de clic directo falló, usando método alternativo: {str(e)[:50]}")
                try:
                    self.driver.execute_script("document.body.click();")
                    logger.info("✓ Clic realizado exitosamente usando método alternativo")
                    return True
                except Exception as js_error:
                    logger.error(f"Error al hacer clic: {js_error}")
                    return False
        except Exception as e:
            logger.error(f"Error en click_anywhere_except: {e}")
            return False

