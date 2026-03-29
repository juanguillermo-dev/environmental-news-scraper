from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def initialize_driver(position="left"):
    """
    Inicializa una instancia de Chrome con configuraciones específicas
    para automatización con Selenium.

    Args:
        position (str): "left" o "right". Define en qué mitad de la pantalla se posicionará la ventana.

    Returns:
        webdriver.Chrome: instancia configurada del navegador.
    """
    screen_width = 1537
    screen_height = 818

    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    # Tamaño de ventana: mitad de la pantalla y 2/3 de altura
    options.add_argument(f"--window-size={int(screen_width/2)},{int(screen_height*(2/3))}")
    
    # User-Agent común para evitar bloqueos por bots
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/114.0.0.0 Safari/537.36"
    )
    
    # Eliminar logs innecesarios de Selenium
    options.add_experimental_option('excludeSwitches', ['enable-logging'])

    # Inicializa el servicio de Chrome usando webdriver-manager
    service = Service(
        ChromeDriverManager().install(),
        log_path="NUL"  # en Linux usar "/dev/null"
    )

    driver = webdriver.Chrome(service=service, options=options)

    # Posiciona la ventana en la mitad izquierda o derecha
    if position == "right":
        driver.set_window_position(int(screen_width/2), 0)
    else:
        driver.set_window_position(0, 0)

    return driver
