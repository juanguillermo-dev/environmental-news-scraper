import os
import pandas as pd
import traceback
from selenium.webdriver import Chrome as Driver
from .scrapers import scrapers_list
from .utils import load_keywords, create_log_function, read_progress, update_progress
from .utils.split_excel import take_last_chunk


class explorer:
    """
    Iterador que recorre progresivamente todas las noticias de todas las keywords 
    usando todos los scrapers disponibles.

    Evita duplicados automáticamente (por URL, link o título).
    Guarda progreso entre ejecuciones y permite reanudar desde donde se interrumpió.
    """

    def __init__(self, exploration_driver: Driver, extraction_driver: Driver, label: str, keywords_path: str):
        # Rutas para registrar el progreso de exploración
        working_directory = rf'outputs/{label}/exploration'
        exec_log_path = working_directory + r'/exec.log'
        keyword_log_path = working_directory + r'/progress.txt'
        scraper_log_path = working_directory + r'/scraper_progress.txt'
        new_in_scraper_log_path = working_directory + r'/word_in_scraper_progress.txt'

        keywords_list = load_keywords(keywords_path)

        if not os.path.exists(working_directory):
            os.makedirs(working_directory)

        self.label = label
        self.exploration_driver = exploration_driver
        self.extraction_driver = extraction_driver
        self.log_message = create_log_function(exec_log_path)

        # Progreso persistente
        self.keyword_log_path = keyword_log_path
        self.scraper_log_path = scraper_log_path
        self.new_in_scraper_log_path = new_in_scraper_log_path

        # Leer progreso anterior
        start_keyword = read_progress(keyword_log_path, self.log_message, 'Lectura de start keyword')
        start_scraper = read_progress(scraper_log_path, self.log_message, 'Lectura de start scraper')
        start_new_in_scraper = read_progress(new_in_scraper_log_path, self.log_message, 'Lectura de start noticia en scraper')

        # VALIDAR que los índices estén en rango válido
        if start_keyword >= len(keywords_list):
            self.log_message(f"⚠️ start_keyword ({start_keyword}) fuera de rango. Reseteando a 0.")
            start_keyword = 0
            update_progress("0", keyword_log_path, self.log_message, "Reset de keyword por fuera de rango")

        if start_scraper >= len(scrapers_list):
            self.log_message(f"⚠️ start_scraper ({start_scraper}) fuera de rango. Reseteando a 0.")
            start_scraper = 0
            update_progress("0", scraper_log_path, self.log_message, "Reset de scraper por fuera de rango")

        # Inicializar iteradores
        self.keywords_iter = iter(keywords_list[start_keyword:])
        
        try:
            self.cur_keyword = next(self.keywords_iter)
        except StopIteration:
            # Si no hay keywords, lanzar error claro
            raise ValueError(f"No hay keywords disponibles en {keywords_path}")
        
        self.cur_keyword_idx = start_keyword

        # Intentar obtener el scraper desde el índice guardado
        self.scrapers = iter(scrapers_list[start_scraper:])
        self.cur_scrapper_idx = start_scraper
        
        try:
            self.cur_scraper = next(self.scrapers)
        except StopIteration:
            # Si ya se procesaron todos los scrapers desde start_scraper, 
            # resetear a scraper 0 y avanzar keyword
            self.log_message(f"⚠️ Todos los scrapers procesados desde índice {start_scraper}. Avanzando a siguiente keyword.")
            
            try:
                self.cur_keyword = next(self.keywords_iter)
                self.cur_keyword_idx += 1
            except StopIteration:
                # Si tampoco hay más keywords, resetear todo
                self.log_message(f"⚠️ No hay más keywords. Reiniciando desde el principio.")
                self.keywords_iter = iter(keywords_list)
                self.cur_keyword = next(self.keywords_iter)
                self.cur_keyword_idx = 0
                update_progress("0", keyword_log_path, self.log_message, "Reset completo de keywords")
            
            # Resetear scrapers
            self.scrapers = iter(scrapers_list)
            self.cur_scraper = next(self.scrapers)
            self.cur_scrapper_idx = 0
            update_progress("0", scraper_log_path, self.log_message, "Reset de scraper al avanzar keyword")

        self.cur_new_in_scraper_idx = start_new_in_scraper

        # --- Sistema de control de duplicados mejorado ---
        self.vistas = set()  # URLs o identificadores ya vistos

        # Inicializar el iterador de noticias
        self.keyword_explorer = self.cur_scraper.create_keyword_expolrer(
            extraction_driver=self.extraction_driver,
            exploration_driver=self.exploration_driver,
            keyword=self.cur_keyword,
            max_news=50,
            start_new_index=self.cur_new_in_scraper_idx
        )

        self.cur_new = 'No se ha asignado una noticia'
        
        self.log_message(f"✨ Explorer inicializado: keyword='{self.cur_keyword}' (#{self.cur_keyword_idx}), scraper='{self.cur_scraper.label}' (#{self.cur_scrapper_idx})")

    def __iter__(self):
        return self

    def _get_news_identifier(self, news_dict):
        """
        Extrae un identificador único de la noticia.
        Prioriza: url > link > title > hash del contenido
        
        Returns:
            str or None: Identificador único de la noticia
        """
        if not isinstance(news_dict, dict):
            return str(hash(str(news_dict)))
        
        # Intentar obtener URL o link
        identifier = news_dict.get("url") or news_dict.get("link")
        
        # Si no hay URL/link pero hay título, usar el título
        if not identifier:
            identifier = news_dict.get("title")
        
        # Si tampoco hay título, usar hash del contenido completo
        if not identifier:
            identifier = str(hash(str(news_dict)))
        
        # Verificar que el identificador sea válido (no None, no vacío)
        if identifier and isinstance(identifier, str) and identifier.strip():
            return identifier.strip()
        
        return None

    def __next__(self):
        """
        Avanza al siguiente elemento de scraping en el orden:
        - Noticia dentro del scraper actual
        - Siguiente scraper para la misma keyword
        - Siguiente keyword (reinicia scrapers)

        Evita duplicados y guarda progreso en cada paso.
        """
        try:
            while True:
                self.cur_new = next(self.keyword_explorer)
                self.cur_new_in_scraper_idx += 1

                # Actualizar progreso de noticia dentro del scraper
                update_progress(
                    str(self.cur_new_in_scraper_idx),
                    self.new_in_scraper_log_path,
                    self.log_message,
                    f"Actualización de la noticia {self.cur_new_in_scraper_idx - 1} -> {self.cur_new_in_scraper_idx}"
                )

                # --- Identificación única de la noticia (MEJORADO) ---
                identifier = self._get_news_identifier(self.cur_new)

                # Si no se pudo extraer un identificador válido, reportar y continuar
                if not identifier:
                    self.log_message(f"⚠️ No se pudo extraer identificador válido de la noticia: {self.cur_new}")
                    continue

                # --- Filtro de duplicados ---
                if identifier in self.vistas:
                    self.log_message(f"🔁 Noticia repetida, se omite: {identifier}")
                    continue
                else:
                    self.vistas.add(identifier)
                    self.log_message(f"✨ Nueva noticia detectada: {identifier}")
                    return self.cur_new

        except StopIteration:
            try:
                # Cambiar al siguiente scraper
                self.cur_scraper = next(self.scrapers)
                self.cur_scrapper_idx += 1
                self.log_message(f"🔄 Cambiando a scraper: {self.cur_scraper.label} (#{self.cur_scrapper_idx})")
                
                # Actualizar progreso del scraper
                update_progress(
                    str(self.cur_scrapper_idx),
                    self.scraper_log_path,
                    self.log_message,
                    f"Cambio a scraper #{self.cur_scrapper_idx}: {self.cur_scraper.label}"
                )
                
                self.keyword_explorer = self.cur_scraper.create_keyword_expolrer(
                    extraction_driver=self.extraction_driver,
                    exploration_driver=self.exploration_driver,
                    keyword=self.cur_keyword,
                    max_news=50,
                    start_new_index=0
                )
                self.cur_new_in_scraper_idx = 0
                update_progress("0", self.new_in_scraper_log_path, self.log_message, "Reset de la noticia en scraper")
                return self.__next__()

            except StopIteration:
                try:
                    # Pasar a la siguiente keyword
                    self.cur_keyword = next(self.keywords_iter)
                    self.cur_keyword_idx += 1
                    self.log_message(f"📌 Nueva keyword: '{self.cur_keyword}' (#{self.cur_keyword_idx})")
                    
                    update_progress(
                        str(self.cur_keyword_idx),
                        self.keyword_log_path,
                        self.log_message,
                        f"Cambio de keyword -> {self.cur_keyword}"
                    )
                    
                    # Resetear scrapers para la nueva keyword
                    self.scrapers = iter(scrapers_list)
                    self.cur_scrapper_idx = 0
                    self.cur_scraper = next(self.scrapers)
                    self.cur_new_in_scraper_idx = 0
                    
                    update_progress("0", self.scraper_log_path, self.log_message, "Reset de scraper en nueva keyword")
                    update_progress("0", self.new_in_scraper_log_path, self.log_message, "Reset de noticia en keyword")
                    
                    self.keyword_explorer = self.cur_scraper.create_keyword_expolrer(
                        extraction_driver=self.extraction_driver,
                        exploration_driver=self.exploration_driver,
                        keyword=self.cur_keyword,
                        max_news=50,
                        start_new_index=0
                    )
                    
                    return self.__next__()

                except StopIteration:
                    raise StopIteration(f'✅ No hay más keywords para explorar en "{self.label}"')