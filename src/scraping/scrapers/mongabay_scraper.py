import datetime
import time
from selenium.webdriver import Chrome as Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup

from .scraper_interface import Scraper

class mongabay_scraper(Scraper):
    def __init__(self, label='Mongabay', timeout=5):
        base_url = "https://es.mongabay.com/"
        super().__init__(label, base_url, timeout)

    def close_all_popups(self, driver):
        """Cierra popups y banners de cookies que puedan aparecer"""
        try:
            # Intentar cerrar banner de cookies si aparece
            accept_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Aceptar')] | //button[contains(text(), 'Accept')]"))
            )
            accept_button.click()
            time.sleep(2)
        except:
            pass
        
        try:
            # Cerrar cualquier otro popup
            close_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Close')] | //button[contains(@class, 'close')]"))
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
            # Buscar botón de siguiente página
            next_button = driver.find_element(By.XPATH, "//a[contains(text(), 'Más noticias')] | //a[contains(@class, 'next')] | //a[contains(text(), 'Siguiente')]")
            driver.execute_script("arguments[0].click();", next_button)
            time.sleep(3)
            return True
        except:
            return False

    def sort_results_by_date(self, driver: Driver):
        """Mongabay no requiere ordenamiento explícito, muestra noticias recientes primero"""
        pass

    def scan_page(self, driver, keyword=None):
        """Escanea la página actual y extrae información de las noticias"""
        time.sleep(2)
        self.scroll_and_load_results(driver=driver)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        noticias = []
        
        # Buscar artículos en la página principal
        # Mongabay usa varias estructuras: article--container, article--slide
        article_containers = soup.find_all('div', class_='article--container')
        
        for article in article_containers:
            link_tag = article.find('a', href=True)
            
            if link_tag and link_tag.get('href'):
                url = link_tag['href']
                
                # Verificar que sea una URL válida de Mongabay
                if 'mongabay.com' in url and '/2025/' in url or '/2024/' in url:
                    # Extraer título
                    title_tag = article.find('h1') or article.find('h3') or article.find('h2')
                    title = title_tag.get_text(strip=True) if title_tag else "Título no disponible"
                    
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
        
        # Buscar fecha en varios formatos posibles
        # Primero intentar con meta tags
        date_meta = soup.find('meta', property='article:published_time')
        if date_meta and date_meta.get('content'):
            try:
                date_str = date_meta['content'].split('T')[0]
                return datetime.datetime.strptime(date_str, '%Y-%m-%d')
            except:
                pass
        
        # Buscar en elementos time
        time_tag = soup.find('time')
        if time_tag:
            datetime_attr = time_tag.get('datetime')
            if datetime_attr:
                try:
                    date_str = datetime_attr.split('T')[0]
                    return datetime.datetime.strptime(date_str, '%Y-%m-%d')
                except:
                    pass
        
        # Buscar en span con clase date
        date_span = soup.find('span', class_='date')
        if date_span:
            date_text = date_span.get_text(strip=True)
            try:
                # Formato: "24 Oct 2025"
                date_obj = datetime.datetime.strptime(date_text, '%d %b %Y')
                return date_obj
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
        title_tag = soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else "Título no disponible"

        # Extraer autor
        author_tag = soup.find('span', class_='byline') or soup.find('a', class_='author')
        author = author_tag.get_text(strip=True) if author_tag else "Autor no disponible"

        # Extraer fecha
        date_tag = soup.find('span', class_='date') or soup.find('time')
        date = date_tag.get_text(strip=True) if date_tag else "Fecha no disponible"

        # Extraer contenido del artículo
        # Mongabay usa article-body o post-content para el contenido principal
        content_container = soup.find('div', class_='article-body') or soup.find('div', class_='post-content')
        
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
        while True:
            print(f"📄 Escaneando página {page_num} de {self.label}...")
            news_batch = self.scan_page(driver)
            
            if not news_batch:
                print(f"✅ No hay más noticias en {self.label}")
                break
            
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
            
            # Si hay muchas noticias antiguas, probablemente ya no hay más recientes
            if old_news_count > 5:
                print(f"⭐ Mayoría de noticias son antiguas, deteniendo exploración")
                break
            
            if not self.next_page(driver):
                break
            
            page_num += 1
            
            # Límite de seguridad
            if page_num > 5:
                print(f"⚠️ Límite de páginas alcanzado")
                break
        
        return all_news