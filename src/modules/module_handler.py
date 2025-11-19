"""
Manejador de módulos: gestiona la ejecución de módulos según configuración
"""
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ModuleHandler:
    """
    Manejador que ejecuta el módulo correspondiente según la configuración en .env
    """
    
    # Registro de módulos disponibles
    # Para agregar nuevos módulos, simplemente importar y agregar aquí
    MODULES = {
        1: None,  # Se importará dinámicamente
        2: None,  # Se importará dinámicamente
    }
    
    @staticmethod
    def _get_module_class(module_number):
        """
        Obtiene la clase del módulo correspondiente al número.
        
        Args:
            module_number: Número del módulo (1, 2, etc.)
            
        Returns:
            class: Clase del módulo correspondiente
        """
        if module_number == 1:
            from .module_1 import Module1
            return Module1
        elif module_number == 2:
            from .module_2 import Module2
            return Module2
        else:
            raise ValueError(f"Módulo {module_number} no está implementado")
    
    @classmethod
    def execute_module(cls, module_number, config, dashboard_page, folder_contents=None, folder_name=None):
        """
        Ejecuta el módulo especificado.
        
        Args:
            module_number: Número del módulo a ejecutar (desde .env)
            config: Instancia de Config con la configuración del sistema
            dashboard_page: Instancia de DashboardPage para interacciones
            folder_contents: Lista opcional con el contenido de la carpeta leída
            folder_name: Nombre opcional de la carpeta sobre la que se hizo clic
            
        Returns:
            bool: True si la ejecución fue exitosa, False en caso contrario
        """
        try:
            if module_number is None:
                logger.info("No se especificó módulo en .env, omitiendo ejecución de módulos")
                return True
            
            logger.info(f"Iniciando ejecución del Módulo {module_number}...")
            
            # Obtener la clase del módulo
            try:
                module_class = cls._get_module_class(module_number)
                logger.info(f"Clase del módulo obtenida: {module_class.__name__}")
            except Exception as e:
                logger.error(f"✗ Error al obtener clase del módulo {module_number}: {e}", exc_info=True)
                return False
            
            # Crear instancia del módulo
            try:
                module_instance = module_class(config, dashboard_page)
                logger.info(f"Instancia del módulo creada: {module_instance.get_name()}")
            except Exception as e:
                logger.error(f"✗ Error al crear instancia del módulo {module_number}: {e}", exc_info=True)
                return False
            
            # Ejecutar el módulo
            try:
                logger.info(f"Ejecutando método execute() del módulo {module_number}...")
                module_instance.execute(folder_contents=folder_contents, folder_name=folder_name)
                logger.info(f"✓ Módulo {module_number} ejecutado exitosamente")
            except Exception as e:
                logger.error(f"✗ Error al ejecutar método execute() del módulo {module_number}: {e}", exc_info=True)
                return False
            
            return True
            
        except ValueError as e:
            logger.error(f"✗ Error de valor: {e}", exc_info=True)
            return False
        except Exception as e:
            logger.error(f"✗ Error inesperado al ejecutar Módulo {module_number}: {e}", exc_info=True)
            return False

