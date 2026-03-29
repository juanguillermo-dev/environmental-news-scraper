import os
import pandas as pd
from selenium.webdriver import Chrome as Driver

class NonStandardNew(Exception):
    """
    Excepción personalizada para indicar que una noticia no cumple con
    el formato esperado o no pudo ser extraída correctamente.
    """
    def __init__(self, new_link):
        super().__init__(f'La noticia no sigue el formato usual: {new_link}')

def new_extractor(driver: Driver, new, scraper):
    """
    Dado un artículo (con metadata) y un driver de Selenium,
    utiliza el scraper proporcionado para extraer su contenido completo.

    Args:
        driver (Driver): Instancia del navegador Selenium.
        new (dict): Diccionario con metadatos mínimos de la noticia:
                    - 'link': URL del artículo
                    - 'keyword': palabra clave usada (opcional)
        scraper: Instancia del scraper a usar

    Returns:
        dict: Contenido estructurado del artículo.

    Raises:
        NonStandardNew: si el artículo no pudo ser extraído por el scraper.
    """
    link = new.get('link') or new.get('url')
    keyword = new.get('keyword')

    try:
        new_content = scraper.get_article_content(driver, link, keyword)
        return new_content
    except Exception as e:
        raise NonStandardNew(link)