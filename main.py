from config.settings import Config
from src.automation.eloqua_automation import EloquaAutomation


def main():
    """Función principal"""
    config = Config()
    automation = EloquaAutomation(config)
    automation.run()


if __name__ == "__main__":
    main()

