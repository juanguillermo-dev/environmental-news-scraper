import os
import pandas as pd
import traceback
from scraping.scrapers.driver import initialize_driver
from scraping.extraction import new_extractor
from structuration import structure_new
from categorization import categorize_news, categorization_tracker

from scraping.scrapers.gist_scraper import gist_scraper
from scraping.scrapers.desmog_scraper import desmog_scraper
from scraping.scrapers.mongabay_scraper import mongabay_scraper
from scraping.scrapers.latinclima_scraper import latinclima_scraper
from scraping.scrapers.carbonbrief_scraper import carbonbrief_scraper
from scraping.scrapers.climatica_scraper import climatica_scraper
from scraping.scrapers.coveringclimatenow_scraper import coveringclimatenow_scraper
from scraping.scrapers.elrevelador_scraper import elrevelador_scraper
from scraping.scrapers.insideclimatenews_scraper import insideclimatenews_scraper


def format_category_name(category: str) -> str:
    """
    Convierte el nombre de categoría de formato interno (con guiones bajos) 
    a formato para visualización (con espacios).
    Ejemplo: "cambio_global_policrisis" -> "cambio global policrisis"
    """
    if category == "none":
        return category
    return category.replace("_", " ")


def main():
    """
    Flujo principal:
    1. Explora todas las noticias recientes (última semana) de Grist, DeSmog, Mongabay y Latinclima
    2. Categoriza cada noticia con IA (categoría, mapa dinámico, radar climático, radar indicador, recursos)
    3. Se detiene cuando alcanza 15 noticias por categoría (90 total)
    4. Genera archivos Excel y CSV
    5. Muestra estadísticas de uso de API y métricas ambientales
    
    IMPORTANTE: Cada ejecución elimina el archivo anterior para mantener solo noticias nuevas
    """
    
    print("\n" + "=" * 70)
    print("🌍 SISTEMA DE SCRAPING DE NOTICIAS AMBIENTALES CON IA")
    print("=" * 70)
    print("📋 Objetivo: 15 noticias por categoría (90 total)")
    print("📅 Periodo: Última semana")
    print("🔎 Fuentes: Grist + DeSmog + Mongabay + Latinclima")
    print("=" * 70 + "\n")
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    output_directory = os.path.join(BASE_DIR, "outputs", "categorias_ia")
    os.makedirs(output_directory, exist_ok=True)
    
    output_file_excel = os.path.join(output_directory, "noticias_categorizadas.xlsx")
    output_file_csv = os.path.join(output_directory, "noticias_categorizadas.csv")
    
    # 🗑️ ELIMINAR ARCHIVOS ANTERIORES SI EXISTEN
    for file_path in [output_file_excel, output_file_csv]:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"🗑️ Archivo anterior eliminado: {file_path}")
    print("📝 Se crearán archivos nuevos con noticias frescas\n")
    
    # Inicializar DataFrame vacío
    result_df = pd.DataFrame()
    
    # Contador de noticias por categoría
    categories = [
        "Transiciones y transformaciones",
        "Cambio global: policrisis",
        "Descarbonización",
        "Justicia ambiental climática",
        "Cultura",
        "Crítica sistémica"
    ]
    
    category_counts = {cat: 0 for cat in categories}
    
    print("📊 Estado inicial de categorías:")
    for cat, count in category_counts.items():
        print(f"   {format_category_name(cat)}: {count}/15")
    
    # Inicializar drivers
    driver_1 = initialize_driver()
    driver_2 = initialize_driver("right")
    
    # Inicializar scrapers
    scrapers = [
        gist_scraper(),
        desmog_scraper(),
        mongabay_scraper(),
        latinclima_scraper(),
        carbonbrief_scraper(),
        climatica_scraper(),
        coveringclimatenow_scraper(),
        elrevelador_scraper(),
        insideclimatenews_scraper()
    ]
    
    # URLs ya procesadas (para evitar duplicados)
    processed_urls = set()
    
    total_news_processed = 0
    
    try:
        for scraper in scrapers:
            if all(count >= 15 for count in category_counts.values()):
                print(f"\n✅ Objetivo alcanzado, saltando {scraper.label}")
                break
            
            print(f"\n{'=' * 70}")
            print(f"🔎 EXPLORANDO: {scraper.label.upper()}")
            print(f"{'=' * 70}")
            
            # Explorar todas las noticias recientes del scraper
            all_news = scraper.explore_all_recent(driver_1, max_days_old=7)
            
            print(f"\n📦 Se encontraron {len(all_news)} noticias en {scraper.label}")
            
            for i, news in enumerate(all_news):
                # Verificar si alcanzamos el objetivo
                if all(count >= 15 for count in category_counts.values()):
                    print("\n🎉 ¡Objetivo de 90 noticias alcanzado!")
                    break
                
                url = news.get('link') or news.get('url')
                
                # Evitar duplicados
                if url in processed_urls:
                    print(f"⭕ Noticia {i+1}/{len(all_news)} ya procesada, omitiendo...")
                    continue
                
                print(f"\n📰 Procesando noticia {i+1}/{len(all_news)} de {scraper.label}")
                print(f"   📌 Título: {news.get('title', 'Sin título')[:70]}...")
                
                # Extraer contenido completo
                try:
                    news_content = new_extractor(driver_2, news, scraper)
                except Exception as e:
                    print(f"   ❌ Error al extraer contenido: {e}")
                    continue
                
                # Categorizar con IA (ahora incluye todas las dimensiones)
                print("   🤖 Categorizando con IA...")
                categorization_result = categorize_news(
                    title=news_content.get('title', ''),
                    content=news_content.get('content', ''),
                    tracker=categorization_tracker
                )
                
                category = categorization_result['category']
                
                # Si no es relevante, descartar
                if category == 'none':
                    print(f"   ⭕ Noticia descartada (no relevante para categorías ambientales)")
                    continue
                
                # Verificar si la categoría ya está completa
                if category_counts[category] >= 15:
                    print(f"   ⭕ Categoría '{format_category_name(category)}' ya completa (15/15), omitiendo...")
                    continue
                
                print(f"   ✅ Categoría asignada: {format_category_name(category)}")
                print(f"   📊 Score de relevancia: {categorization_result['relevance_score']}/10")
                print(f"   🗺️  Mapa dinámico: {categorization_result['mapa_dinamico']}")
                print(f"   📡 Radar climático: {categorization_result['radar_climatico']}")
                print(f"   📈 Radar indicador: {categorization_result['radar_indicador']}")
                print(f"   📚 Recursos: {categorization_result['recursos']}")
                
                # Estructurar con IA
                print("   🎨 Estructurando contenido...")
                try:
                    structured_news = structure_new(news_content)
                    
                    # ✨ Añadir información de categorización (TODAS LAS DIMENSIONES)
                    # IMPORTANTE: Convertir ai_category a formato con espacios
                    structured_news['ai_category'] = format_category_name(category)
                    structured_news['ai_relevance_score'] = categorization_result['relevance_score']
                    structured_news['ai_reasoning'] = categorization_result['reasoning']
                    structured_news['mapa_dinamico'] = categorization_result['mapa_dinamico']
                    structured_news['radar_climatico'] = categorization_result['radar_climatico']
                    structured_news['radar_indicador'] = categorization_result['radar_indicador']
                    structured_news['recursos'] = categorization_result['recursos']
                    structured_news['fuente'] = scraper.label
                    
                    # Guardar en DataFrame
                    result_df = pd.concat([result_df, structured_news], ignore_index=True)
                    
                    # 💾 Guardar AMBOS archivos (Excel y CSV)
                    result_df.to_excel(output_file_excel, index=False)
                    result_df.to_csv(output_file_csv, index=False, encoding='utf-8-sig')
                    
                    processed_urls.add(url)
                    category_counts[category] += 1
                    total_news_processed += 1
                    
                    print(f"   💾 Noticia #{total_news_processed} guardada (Excel + CSV)")
                    print(f"   📈 Progreso de '{format_category_name(category)}': {category_counts[category]}/15")
                    
                except Exception as e:
                    print(f"   ❌ Error al estructurar: {e}")
                    traceback.print_exc()
                    continue
            
            print(f"\n✅ Finalizado scraping de {scraper.label}")
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Proceso interrumpido por el usuario")
    
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        traceback.print_exc()
    
    finally:
        driver_1.quit()
        driver_2.quit()
        print("\n🧹 Navegadores cerrados")
    
    # Resumen final
    print("\n" + "=" * 70)
    print("📊 RESUMEN FINAL")
    print("=" * 70)
    print(f"📰 Total de noticias procesadas: {total_news_processed}")
    print(f"💾 Archivos guardados en:")
    print(f"   - Excel: {output_file_excel}")
    print(f"   - CSV: {output_file_csv}")
    print("\n📈 Noticias por categoría:")
    for cat, count in category_counts.items():
        status = "✅" if count >= 15 else "🔄"
        print(f"   {status} {format_category_name(cat)}: {count}/15")
    print("=" * 70)
    
    # Mostrar estadísticas de uso de API y métricas ambientales
    categorization_tracker.print_summary(num_news=total_news_processed)


if __name__ == "__main__":
    main()