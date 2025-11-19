"""
Configuración del proyecto
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()


@dataclass
class LoginCredentials:
    """Credenciales de login"""
    sitename: str
    username: str
    password: str


@dataclass
class BrowserConfig:
    """Configuración del navegador"""
    headless: bool = False
    implicit_wait: int = 10
    page_load_timeout: int = 30


class Config:
    """Configuración principal de la aplicación"""
    
    # URLs
    LOGIN_URL = os.getenv("ELOQUA_LOGIN_URL", "https://login.eloqua.com/")
    
    # Credenciales (desde variables de entorno)
    CREDENTIALS = LoginCredentials(
        sitename=os.getenv("ELOQUA_SITENAME", ""),
        username=os.getenv("ELOQUA_USERNAME", ""),
        password=os.getenv("ELOQUA_PASSWORD", "")
    )
    
    # Configuración del navegador
    BROWSER = BrowserConfig(
        headless=os.getenv("BROWSER_HEADLESS", "False").lower() == "true",
        implicit_wait=int(os.getenv("BROWSER_IMPLICIT_WAIT", "10")),
        page_load_timeout=int(os.getenv("BROWSER_PAGE_LOAD_TIMEOUT", "30"))
    )
    
    # Selectores de elementos
    SELECTORS = {
        "sitename": "//*[@id='sitename']",
        "username": "//*[@id='username']",
        "password": "//*[@id='password']",
        "login_button": [
            "//button[contains(text(), 'Login') or contains(text(), 'Sign In') or contains(text(), 'Iniciar')]",
            "//input[@type='submit']",
            "//*[contains(@id, 'login') or contains(@id, 'submit')]"
        ],
        "hamburger_menu": "//*[@id='hamburger-menu']/i",
        "hamburger_orchestration": "//*[@id='hamburger-list-item-orchestration']/a",
        "hamburger_orchestration_campaigns": "//*[@id='hamburger-list-item-orchestration-campaigns']/a",
        "hamburger_orchestration_first_item": "//*[@id='hamburger-list-item-orchestration']/ul/li[1]/a",
        "hamburger_audience": "//*[@id='hamburger-list-item-audience']/a",
        "hamburger_audience_tools": "//*[@id='hamburger-list-item-audience-tools']/a",
        "hamburger_audience_tools_contactLists": "//*[@id='hamburger-list-item-audience-tools-contactLists']/a",
        "hamburger_audience_tools_first_item": "//*[@id='hamburger-list-item-audience-tools']/ul/li[1]/a",
        "hamburger_audience_first_item": "//*[@id='hamburger-list-item-audience']/ul/li[1]/a",
        "excluded_div": "//*[@id='sc15444']/div",
        "campaigns_search_input_css": "input.oj-inputtext-input.oj-text-field-input[placeholder='Buscar']",
        "campaigns_search_input_xpath": "//input[@placeholder='Buscar' and contains(@class, 'oj-inputtext-input')]",
        "campaigns_search_input_fallback": "//input[@aria-label='Buscar' and contains(@class, 'oj-inputtext-input')]",
        "campaigns_table_css": "table.oj-table-element tbody.oj-table-body",
        "campaigns_table_xpath": "//*[@id='campaigns-launchpad-page-table']/div[1]/table/tbody",
        "campaigns_table_row_css": "tr.oj-table-body-row",
        "campaigns_table_data_cell_css": "td.oj-table-data-cell",
        "campaigns_table_name_link_css": "a.elj-name-icon-text",
        "create_folder_button_css": "oj-c-button[data-action-id='CreateFolder'] button",
        "folder_name_input_css": "oj-input-text.oj-required input.oj-inputtext-input",
        "save_folder_button_xpath": "//*[@id='campaigns-launchpad-page-create-folder-drawer-create-edit-drawer-template']/div/div[3]/div/oj-toolbar[1]/oj-c-button[2]/button",
        "save_folder_button_css": "oj-c-button[data-action-id='Save'] button, oj-c-button[data-action-id='Create'] button",
        "save_folder_button_share_list_css": "button[aria-label='Crear']",
        "save_folder_button_share_list_xpath": "//button[@aria-label='Crear']",
        "share_list_created_at_header_xpath": "//th[@abbr='Fecha de creación']",
        "share_list_created_at_header_css": "th[abbr='Fecha de creación']",
        "share_list_table_css": "oj-table#contact-lists-launchpad-page-table table.oj-table-element"
    }
    
    # Textos de búsqueda
    CAMPAIGNS_SEARCH_TEXT = os.getenv("CAMPAIGNS_SEARCH_TEXT", "02 | Educación Ejecutiva")
    
    # Nombre de carpeta a crear
    NEW_FOLDER_NAME = os.getenv("NEW_FOLDER_NAME", "2026")
    
    # Módulo a ejecutar (desde .env: MODULO=1, MODULO=2, etc.)
    # Si no se define o es None, no se ejecutará ningún módulo
    MODULO = os.getenv("MODULO")
    if MODULO:
        try:
            MODULO = int(MODULO)
        except ValueError:
            MODULO = None
    
    # Ruta de navegación del sidebar (desde .env: NAVIGATION_ROUTE=CAMPAIGNS, NAVIGATION_ROUTE=SHARE_LIST, etc.)
    # Define qué sección del sidebar se debe navegar después de abrir el menú hamburguesa
    NAVIGATION_ROUTE = os.getenv("NAVIGATION_ROUTE", "CAMPAIGNS").upper()
    
    # Timeouts (optimizados para mejor performance)
    ELEMENT_WAIT_TIMEOUT = int(os.getenv("ELEMENT_WAIT_TIMEOUT", "10"))  # Timeout para elementos críticos
    QUICK_WAIT_TIMEOUT = int(os.getenv("QUICK_WAIT_TIMEOUT", "5"))       # Timeout rápido para elementos que deberían estar disponibles
    ACTION_DELAY = int(os.getenv("ACTION_DELAY", "1"))                   # Delay entre acciones
    MENU_WAIT_DELAY = int(os.getenv("MENU_WAIT_DELAY", "2"))             # Delay antes de abrir menú
    SEARCH_PROCESSING_DELAY = int(os.getenv("SEARCH_PROCESSING_DELAY", "1"))  # Delay específico para procesamiento de búsqueda

