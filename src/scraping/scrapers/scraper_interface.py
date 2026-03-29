from abc import ABC, abstractmethod
from warnings import deprecated
import time
import datetime
from selenium.webdriver import Chrome as Driver

class Scraper(ABC):
    """
    Clase base abstracta para scrapers de portales de noticias. Define la interfaz y comportamiento común
    para realizar exploración, navegación, extracción y estructuración de artículos desde un sitio web.
    """

    def __init__(self, label: str, base_url: str, timeout: int = 5):
        """
        Inicializa un scraper con configuración básica.

        Args:
            label (str): Identificador del scraper (nombre del portal).
            base_url (str): URL base del sitio, con un placeholder `{query}` para la palabra clave.
            timeout (int, optional): Tiempo de espera por defecto entre interacciones con Selenium.
        """
        self.BASE_URL = base_url
        self.timeout = timeout
        self.label = label

    def scroll_and_load_results(self, driver: Driver) -> None:
        """
        Realiza scroll en la página actual hasta que no se carguen más resultados.
        Útil para sitios que cargan contenido dinámicamente al hacer scroll.
        """
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

    @abstractmethod
    def close_all_popups(self, driver: Driver) -> None:
        """
        Cierra ventanas emergentes o modales que interfieran con la interacción de Selenium.
        """
        pass

    @abstractmethod
    def next_page(self, driver: Driver) -> bool:
        """
        Avanza a la siguiente página de resultados si existe.

        Args:
            driver (Driver): Navegador de Selenium posicionado en una página de resultados.

        Returns:
            bool: True si se logró avanzar a la siguiente página, False si no hay más resultados.
        """
        pass

    @abstractmethod
    def scan_page(self, driver: Driver, keyword) -> list[str]:
        """
        Escanea la página actual y retorna una lista de artículos relevantes.

        Args:
            driver (Driver): Navegador de Selenium en la página actual.
            keyword (str): Palabra clave que se está explorando.

        Returns:
            list[str]: Lista de diccionarios con información básica de las noticias encontradas.
        """
        pass

    @deprecated("""Esta función no realiza exploración completa por palabra clave. 
                  Use create_keyword_explorer para un flujo iterativo más robusto.""")
    def obtener_resultados_busqueda(self, query: str, driver: Driver):
        """
        Realiza una exploración básica y secuencial de resultados para una palabra clave.

        Args:
            query (str): Palabra clave a buscar.
            driver (Driver): Navegador que se utilizará para la navegación.

        Returns:
            list: Lista de noticias obtenidas para la palabra clave.
        """
        url = self.BASE_URL.format(query=query)
        driver.get(url)
        time.sleep(5)
        self.close_all_popups(driver)
        noticias = self.scan_page(driver=driver, keyword=query)
        i = 2
        print(f'    EXPLORACIÓN - {query}')
        while self.next_page(driver=driver):
            print(f'    Explorando página {i} de resultados')
            noticias += self.scan_page(driver=driver, keyword=query)
            i += 1

        return noticias

    @abstractmethod
    def get_new_date(self, driver: Driver, new_dict) -> datetime.datetime:
        """
        Extrae la fecha de publicación de una noticia.

        Args:
            driver (Driver): Navegador posicionado en el artículo.
            new_dict (dict): Diccionario con metadatos del artículo.

        Returns:
            datetime: Fecha de la noticia.
        """
        pass

    @abstractmethod
    def sort_results_by_date(self, driver: Driver):
        """
        Ordena los resultados de búsqueda por fecha descendente (más recientes primero).

        Args:
            driver (Driver): Navegador posicionado en una página de resultados.
        """
        pass

    def create_keyword_expolrer(self_scraper, exploration_driver: Driver, extraction_driver: Driver,
                                 keyword: str, max_news: int, start_new_index: int = 0):
        """
        Crea un iterador que recorre las noticias asociadas a una palabra clave, filtrando por fecha.

        Args:
            exploration_driver (Driver): Driver usado para navegar entre resultados.
            extraction_driver (Driver): Driver usado para abrir cada artículo y extraer fecha.
            keyword (str): Palabra clave a buscar.
            max_news (int): Cantidad máxima de noticias que se desean explorar.
            start_new_index (int): Índice desde el cual continuar en la exploración.

        Returns:
            keyword_explorer: Iterador que retorna artículos válidos de forma secuencial.
        """

        class keyword_explorer:
            def __init__(self):
                self.max_news = max_news
                self.news_explored = 0
                self.min_date = datetime.datetime.now() - datetime.timedelta(days=30)

                self.url = self_scraper.BASE_URL.format(query=keyword)
                exploration_driver.get(self.url)
                time.sleep(5)
                self_scraper.close_all_popups(exploration_driver)
                self_scraper.sort_results_by_date(driver=exploration_driver)
                self.current_page_news = iter(self_scraper.scan_page(driver=exploration_driver, keyword=keyword))

                # Avanza el iterador hasta el índice especificado
                for _ in range(start_new_index):
                    next(self.current_page_news)

            def __iter__(self):
                return self

            def __next__(self):
                if self.news_explored >= self.max_news:
                    raise StopIteration

                try:
                    next_new = next(self.current_page_news)
                except StopIteration:
                    if self_scraper.next_page(driver=exploration_driver):
                        self_scraper.sort_results_by_date(driver=exploration_driver)
                        self.current_page_news = iter(self_scraper.scan_page(driver=exploration_driver, keyword=keyword))
                        next_new = next(self.current_page_news)
                    else:
                        raise StopIteration

                try:
                    new_date = self_scraper.get_new_date(extraction_driver, next_new)
                except:
                    # Si no se puede obtener fecha, intenta con la siguiente
                    return self.__next__()

                if new_date >= self.min_date:
                    self.news_explored += 1
                    return next_new
                else:
                    # Ignora noticias demasiado antiguas
                    raise StopIteration

        return keyword_explorer()

    @abstractmethod
    def get_article_content(self, driver: Driver, new_url, keyword):
        """
        Extrae el contenido completo de un artículo.

        Args:
            driver (Driver): Navegador posicionado en el artículo.
            new_url (str): URL del artículo a extraer.
            keyword (str): Palabra clave usada para encontrar la noticia.

        Returns:
            dict: Diccionario con título, autor, fecha, cuerpo, etc.
        """
        pass