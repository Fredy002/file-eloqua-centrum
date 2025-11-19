"""
Maneja las operaciones de la página de login
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from src.core.base_page import BasePage
from src.core.browser_manager import BrowserManager
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class LoginPage(BasePage):
    """Maneja las operaciones de la página de login"""
    
    def fill_login_form(self, credentials) -> bool:
        """Llena el formulario de login completo"""
        logger.info("Iniciando llenado del formulario de login...")
        
        fields_filled = [
            self.fill_field(
                "sitename",
                credentials.sitename,
                self.config.SELECTORS["sitename"]
            ),
            self.fill_field(
                "username",
                credentials.username,
                self.config.SELECTORS["username"]
            ),
            self.fill_field(
                "password",
                credentials.password,
                self.config.SELECTORS["password"]
            )
        ]
        
        if all(fields_filled):
            logger.info("Formulario de login llenado correctamente")
            return True
        else:
            logger.error("Error al llenar algunos campos del formulario")
            return False
    
    def click_login_button(self) -> bool:
        """Intenta hacer clic en el botón de login usando múltiples estrategias"""
        logger.info("Buscando botón de login...")
        
        for i, selector in enumerate(self.config.SELECTORS["login_button"]):
            try:
                login_button = self.wait.until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                login_button.click()
                logger.info(f"Botón de login encontrado y presionado (estrategia {i+1})")
                return True
            except (TimeoutException, NoSuchElementException):
                continue
            except Exception as e:
                logger.warning(f"Error al intentar estrategia {i+1}: {e}")
                continue
        
        logger.error("No se pudo encontrar el botón de login con ninguna estrategia")
        return False
    
    def login(self, credentials) -> bool:
        """Ejecuta el proceso completo de login"""
        if not self.fill_login_form(credentials):
            return False
        
        time.sleep(self.config.ACTION_DELAY)
        
        if not self.click_login_button():
            return False
        
        logger.info("Proceso de login completado")
        return True

