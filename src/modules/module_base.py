"""
Clase base para todos los módulos
"""
from abc import ABC, abstractmethod
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class BaseModule(ABC):
    """
    Clase base abstracta para todos los módulos del sistema.
    Todos los módulos deben heredar de esta clase e implementar el método execute.
    """
    
    def __init__(self, config, dashboard_page):
        """
        Inicializa el módulo base.
        
        Args:
            config: Instancia de Config con la configuración del sistema
            dashboard_page: Instancia de DashboardPage para interacciones con la página
        """
        self.config = config
        self.dashboard_page = dashboard_page
        # Usar el sistema de logging centralizado
        self.logger = setup_logger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def execute(self, folder_contents=None, folder_name=None):
        """
        Método abstracto que debe ser implementado por cada módulo.
        Este método contiene la lógica específica del módulo.
        
        Args:
            folder_contents: Lista opcional con el contenido de la carpeta leída
            folder_name: Nombre opcional de la carpeta sobre la que se hizo clic
        """
        pass
    
    def get_name(self):
        """
        Retorna el nombre del módulo.
        
        Returns:
            str: Nombre del módulo
        """
        return self.__class__.__name__

