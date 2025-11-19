"""
Clase principal que orquesta la automatización
"""
import time
from src.core.browser_manager import BrowserManager
from src.pages.login_page import LoginPage
from src.pages.dashboard_page import DashboardPage
from config.settings import Config
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class EloquaAutomation:
    """Clase principal que orquesta la automatización"""
    
    def __init__(self, config: Config):
        self.config = config
        self.browser_manager = BrowserManager(config)
        self.login_page: LoginPage = None
        self.dashboard_page: DashboardPage = None
    
    def run(self):
        """Ejecuta el flujo principal de automatización"""
        try:
            self.browser_manager.initialize()
            self.browser_manager.navigate_to(self.config.LOGIN_URL)
            
            self.login_page = LoginPage(self.browser_manager, self.config)
            
            if self.login_page.login(self.config.CREDENTIALS):
                logger.info("Login exitoso")
                time.sleep(self.config.ACTION_DELAY * 2)
                
                self.dashboard_page = DashboardPage(self.browser_manager, self.config)
                self.dashboard_page.navigate_menu()
                logger.info("Proceso de automatización completado")
            else:
                logger.error("Error en el proceso de login")
            
        except Exception as e:
            logger.error(f"Error en la ejecución: {e}", exc_info=True)
        finally:
            self.browser_manager.close()

