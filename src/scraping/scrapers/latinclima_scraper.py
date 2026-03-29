import datetime
import time
from selenium.webdriver import Chrome as Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup

from .scraper_interface import Scraper

class latinclima_scraper(Scraper):
    def __init__(self, label='Latin Clima', timeout=5):
        base_url = "https://latinclima.org/es"
        super().__init__(label, base_url, timeout)

    def close_all_popups(self, driver):
        """Cierra popups y banners que puedan aparecer"""
        try:
            # Intentar cerrar cualquier popup
            close_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@class, 'close')] | //button[contains(text(), 'Cerrar')]"))
            )
            close_button.click()
            time.sleep(2)
        except:
            try:
                driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                time.sleep(2)
            except:
                pass

    def next_page(self, driver):
        """Intenta navegar a la siguiente página de resultados"""
        try:
            # Buscar botón de siguiente página o "Load more"
            next_button = driver.find_element(By.XPATH, "//a[contains(text(), 'Siguiente')] | //a[contains(@class, 'next')] | //button[contains(text(), 'Más')]")
            driver.execute_script("arguments[0].click();", next_button)
            time.sleep(3)
            return True
        except:
            return False

    def sort_results_by_date(self, driver: Driver):
        """Latinclima ya muestra noticias recientes primero"""
        pass

    def scan_page(self, driver, keyword=None):
        """Escanea la página actual y extrae información de las noticias"""
        time.sleep(2)
        self.scroll_and_load_results(driver=driver)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        noticias = []
        
        # Buscar artículos usando la clase 'item-list noticias'
        article_items = soup.find_all('div', class_='item-list noticias')
        
        for article in article_items:
            # Buscar el título con link
            title_link = article.find('h3', class_='item-title')
            if title_link:
                link_tag = title_link.find('a', href=True)
                
                if link_tag and link_tag.get('href'):
                    url = link_tag['href']
                    
                    # Completar URL si es relativa
                    if url.startswith('/es/'):
                        url = 'https://latinclima.org' + url
                    
                    # Verificar que sea una URL de artículo válida
                    if 'articulos' in url:
                        title = link_tag.get_text(strip=True)
                        
                        noticias.append({
                            "title": title,
                            "link": url,
                            "keyword": None,
                            "scraper": self.label
                        })
        
        return noticias

    def get_new_date(self, driver, new_dict) -> datetime.datetime:
        """Extrae la fecha de publicación de una noticia"""
        new_url = new_dict['link']
        driver.get(new_url)
        
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except:
            return datetime.datetime.now()
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Buscar fecha en elemento time con clase datetime
        time_tag = soup.find('time', class_='datetime')
        if time_tag:
            datetime_attr = time_tag.get('datetime')
            if datetime_attr:
                try:
                    # Formato: "2025-10-23T12:00:00Z"
                    date_str = datetime_attr.split('T')[0]
                    return datetime.datetime.strptime(date_str, '%Y-%m-%d')
                except:
                    pass
            
            # Intentar parsear el texto de la fecha
            date_text = time_tag.get_text(strip=True)
            try:
                # Formato: "23 Octubre 2025"
                # Mapeo de meses en español
                meses = {
                    'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
                    'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
                    'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
                }
                
                parts = date_text.lower().split()
                if len(parts) == 3:
                    dia = int(parts[0])
                    mes = meses.get(parts[1])
                    año = int(parts[2])
                    
                    if mes:
                        return datetime.datetime(año, mes, dia)
            except:
                pass
        
        # Buscar en span con clase post-date
        date_span = soup.find('span', class_='post-date')
        if date_span:
            time_tag = date_span.find('time')
            if time_tag:
                date_text = time_tag.get_text(strip=True)
                try:
                    meses = {
                        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
                        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
                        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
                    }
                    
                    parts = date_text.lower().split()
                    if len(parts) == 3:
                        dia = int(parts[0])
                        mes = meses.get(parts[1])
                        año = int(parts[2])
                        
                        if mes:
                            return datetime.datetime(año, mes, dia)
                except:
                    pass
        
        # Si no se encuentra fecha, retornar fecha actual
        return datetime.datetime.now()

    def get_article_content(self, driver, new_url, keyword=None):
        """Extrae el contenido completo de un artículo"""
        driver.get(new_url)
        time.sleep(2.5)
        
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except:
            pass
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        # Extraer título
        title_tag = soup.find('h1') or soup.find('h2', class_='item-title')
        title = title_tag.get_text(strip=True) if title_tag else "Título no disponible"

        # Extraer autor
        author_tag = soup.find('div', class_='field-name-field-autores') or soup.find('span', class_='author')
        author = author_tag.get_text(strip=True) if author_tag else "Autor no disponible"

        # Extraer fecha
        date_tag = soup.find('time', class_='datetime') or soup.find('span', class_='post-date')
        date = date_tag.get_text(strip=True) if date_tag else "Fecha no disponible"

        # Extraer contenido del artículo
        # Latinclima usa 'field-name-body' o 'wp-content' para el contenido principal
        content_container = soup.find('div', class_='field-name-body') or soup.find('div', class_='wp-content')
        
        if content_container:
            paragraphs = content_container.find_all(['p', 'h2', 'h3'])
            content = '\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        else:
            # Si no encuentra el contenedor principal, buscar todos los párrafos
            paragraphs = soup.find_all(['p'])
            content = '\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        content = content if content else "Contenido no disponible."

        return {
            'title': title,
            'author': author,
            'date': date,
            'content': content,
            'url': new_url,
            'keyword': keyword,
        }

    def explore_all_recent(self, driver: Driver, max_days_old: int = 7):
        """Explora todas las noticias recientes del sitio"""
        driver.get(self.BASE_URL)
        time.sleep(3)
        self.close_all_popups(driver)
        
        all_news = []
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=max_days_old)
        
        page_num = 1
        print(f"📄 Escaneando página {page_num} de {self.label}...")
        news_batch = self.scan_page(driver)
        
        if not news_batch:
            print(f"⚠️ No se encontraron noticias en {self.label}")
            return all_news
        
        print(f"   ✅ Encontradas {len(news_batch)} noticias")
        
        valid_news = []
        old_news_count = 0
        
        for news in news_batch:
            try:
                news_date = self.get_new_date(driver, news)
                if news_date >= cutoff_date:
                    valid_news.append(news)
                else:
                    old_news_count += 1
            except Exception as e:
                print(f"⚠️ Error obteniendo fecha: {e}")
                continue
        
        print(f"   📅 Válidas: {len(valid_news)}, Antiguas: {old_news_count}")
        
        all_news.extend(valid_news)
        
        return all_news