"""
Gestión del navegador y operaciones básicas de Selenium
"""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from src.utils.logger import setup_logger
from config.settings import Config

logger = setup_logger(__name__)


class BrowserManager:
    """Gestiona la inicialización y cierre del navegador"""
    
    def __init__(self, config: Config):
        self.config = config
        self.driver: webdriver.Chrome = None
        self.wait: WebDriverWait = None
    
    def initialize(self) -> webdriver.Chrome:
        """Inicializa el navegador Chrome con configuración optimizada"""
        chrome_options = Options()
        
        if self.config.BROWSER.headless:
            chrome_options.add_argument("--headless")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(self.config.BROWSER.implicit_wait)
        self.driver.set_page_load_timeout(self.config.BROWSER.page_load_timeout)
        self.driver.maximize_window()
        
        self.wait = WebDriverWait(self.driver, self.config.ELEMENT_WAIT_TIMEOUT)
        
        logger.info("Navegador inicializado correctamente (ventana maximizada)")
        return self.driver
    
    def close(self):
        """Cierra el navegador"""
        if self.driver:
            self.driver.quit()
            logger.info("Navegador cerrado")
    
    def navigate_to(self, url: str):
        """Navega a una URL específica"""
        logger.info(f"Navegando a: {url}")
        self.driver.get(url)
        
        # Esperar a que la página cargue completamente
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        logger.info(f"Página cargada. Título: {self.driver.title}")

