import datetime
import time
from selenium.webdriver import Chrome as Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup

from scraping.scrapers.scraper_interface import Scraper

class elrevelador_scraper(Scraper):
    def __init__(self, label='The Revelator', timeout=5):
        base_url = "https://therevelator.org/"
        super().__init__(label, base_url, timeout)

    def close_all_popups(self, driver):
        try:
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
        try:
            next_button = driver.find_element(By.XPATH, "//a[contains(@class, 'next')] | //a[contains(text(), 'Siguiente')]")
            driver.execute_script("arguments[0].click();", next_button)
            time.sleep(3)
            return True
        except:
            return False

    def sort_results_by_date(self, driver: Driver):
        pass

    def scan_page(self, driver, keyword=None):
        time.sleep(2)
        self.scroll_and_load_results(driver=driver)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        noticias = []
        
        # Buscar grid items bajo HEADLINES
        grid_items = soup.find_all('div', class_='vc_grid-item')
        
        for item in grid_items:
            # Buscar el link principal del artículo
            link_tag = item.find('a', class_='vc_gitem-link', href=True)
            
            if link_tag and link_tag.get('href') and 'therevelator.org' in link_tag['href']:
                url = link_tag['href']
                
                # Extraer título del custom heading
                title_div = item.find('div', class_='regular-story-title')
                if title_div:
                    title_link = title_div.find('a')
                    title = title_link.get_text(strip=True) if title_link else link_tag.get_text(strip=True)
                else:
                    title = link_tag.get_text(strip=True)
                
                if title and len(title) > 10:
                    noticias.append({
                        "title": title,
                        "link": url,
                        "keyword": None,
                        "scraper": self.label
                    })
        
        return noticias

    def get_new_date(self, driver, new_dict) -> datetime.datetime:
        new_url = new_dict['link']
        driver.get(new_url)
        
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except:
            return datetime.datetime.now()
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        time_tag = soup.find('time')
        if time_tag and time_tag.get('datetime'):
            try:
                date_str = time_tag['datetime'].split('T')[0]
                return datetime.datetime.strptime(date_str, '%Y-%m-%d')
            except:
                pass
        
        return datetime.datetime.now()

    def get_article_content(self, driver, new_url, keyword=None):
        driver.get(new_url)
        time.sleep(2.5)
        
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        except:
            pass
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        title_tag = soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else "Título no disponible"

        author_tag = soup.find('span', class_='author') or soup.find('a', class_='author')
        author = author_tag.get_text(strip=True) if author_tag else "Autor no disponible"

        date_tag = soup.find('time')
        date = date_tag.get_text(strip=True) if date_tag else "Fecha no disponible"

        content_container = soup.find('div', class_='entry-content') or soup.find('article')
        
        if content_container:
            paragraphs = content_container.find_all(['p', 'h2', 'h3'])
            content = '\n'.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        else:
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
        driver.get(self.BASE_URL)
        time.sleep(3)
        self.close_all_popups(driver)
        
        all_news = []
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=max_days_old)
        
        page_num = 1
        print(f"🔄 Escaneando página {page_num} de {self.label}...")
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