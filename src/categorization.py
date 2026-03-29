import os
from openai import OpenAI
from dotenv import load_dotenv
import json
import time


class NewsCategorizationTracker:
    """
    Rastrea el uso de la API de OpenAI durante la categorización.
    Incluye métricas de impacto ambiental y almacenamiento.
    """
    def __init__(self):
        self.total_prompt_tokens = 0
        self.total_completion_tokens = 0
        self.total_tokens = 0
        self.api_calls = 0
        self.cost_per_1k_prompt = 0.00015
        self.cost_per_1k_completion = 0.0006
        
        self.start_time = time.time()
        self.co2_per_1k_tokens = 0.0016
    
    def add_usage(self, usage):
        """Agrega información de uso de una llamada a la API."""
        self.total_prompt_tokens += usage.prompt_tokens
        self.total_completion_tokens += usage.completion_tokens
        self.total_tokens += usage.total_tokens
        self.api_calls += 1
    
    def get_total_cost(self):
        """Calcula el costo total en USD."""
        prompt_cost = (self.total_prompt_tokens / 1000) * self.cost_per_1k_prompt
        completion_cost = (self.total_completion_tokens / 1000) * self.cost_per_1k_completion
        return prompt_cost + completion_cost
    
    def get_carbon_footprint(self):
        carbon_kg = (self.total_tokens / 1000) * self.co2_per_1k_tokens
        return carbon_kg
    
    def get_carbon_equivalents(self):
        carbon_kg = self.get_carbon_footprint()
        
        equivalents = {
            'arboles_anual': carbon_kg / 21,
            'cargas_smartphone': carbon_kg / 0.008,
            'km_auto': carbon_kg / 0.12,
            'busquedas_google': carbon_kg / 0.0002
        }
        
        return equivalents
    
    def get_elapsed_time(self):
        elapsed_seconds = time.time() - self.start_time
        
        hours = int(elapsed_seconds // 3600)
        minutes = int((elapsed_seconds % 3600) // 60)
        seconds = int(elapsed_seconds % 60)
        
        return hours, minutes, seconds
    
    def estimate_cloud_storage(self, num_news):
        avg_size_per_news_kb = 65
        total_size_kb = num_news * avg_size_per_news_kb
        total_size_mb = total_size_kb / 1024
        
        co2_per_mb_year = 0.0000003
        co2_storage = total_size_mb * co2_per_mb_year
        
        co2_per_mb_transfer = 0.000001
        co2_upload = total_size_mb * co2_per_mb_transfer
        
        return {
            'file_size_kb': round(total_size_kb, 2),
            'file_size_mb': round(total_size_mb, 2),
            'co2_storage_annual_kg': round(co2_storage, 6),
            'co2_upload_kg': round(co2_upload, 6),
            'co2_total_kg': round(co2_storage + co2_upload, 6)
        }
    
    def print_summary(self, num_news=0):
        print("\n" + "=" * 80)
        print("📊 RESUMEN DE USO DE API DE OPENAI Y MÉTRICAS AMBIENTALES")
        print("=" * 80)
        
        print("\n🤖 USO DE API:")
        print(f"   📢 Total de llamadas a la API: {self.api_calls}")
        print(f"   📥 Tokens de entrada (prompt): {self.total_prompt_tokens:,}")
        print(f"   📤 Tokens de salida (completion): {self.total_completion_tokens:,}")
        print(f"   📄 Total de tokens: {self.total_tokens:,}")
        print(f"   💰 Costo estimado: ${self.get_total_cost():.4f} USD")
        
        hours, minutes, seconds = self.get_elapsed_time()
        print("\n⏱️  TIEMPO DE EJECUCIÓN:")
        if hours > 0:
            print(f"   🕐 Tiempo total: {hours}h {minutes}m {seconds}s")
        elif minutes > 0:
            print(f"   🕐 Tiempo total: {minutes}m {seconds}s")
        else:
            print(f"   🕐 Tiempo total: {seconds}s")
        
        carbon_kg = self.get_carbon_footprint()
        carbon_g = carbon_kg * 1000
        equivalents = self.get_carbon_equivalents()
        
        print("\n🌍 HUELLA DE CARBONO (Procesamiento IA):")
        print(f"   🌱 CO₂ generado: {carbon_g:.4f} gramos ({carbon_kg:.6f} kg)")
        
        if carbon_kg < 0.001:
            print("   ✅ Impacto MUY BAJO - Similar a ver 10 minutos de Netflix")
        elif carbon_kg < 0.01:
            print("   ✅ Impacto BAJO - Similar a cargar tu celular 2 veces")
        elif carbon_kg < 0.1:
            print("   ⚠️  Impacto MODERADO - Similar a manejar 1 km")
        else:
            print("   ⚠️  Impacto ALTO - Considera optimizar el número de consultas")
        
        if num_news > 0:
            storage = self.estimate_cloud_storage(num_news)
            
            print("\n☁️  IMPACTO DE ALMACENAMIENTO EN LA NUBE:")
            print(f"   📦 Tamaño estimado del archivo: {storage['file_size_kb']:.2f} KB ({storage['file_size_mb']:.2f} MB)")
            
            if storage['file_size_mb'] < 1:
                print("   ✅ Archivo pequeño - Impacto mínimo en almacenamiento")
            elif storage['file_size_mb'] < 5:
                print("   ✅ Tamaño moderado - Impacto bajo en almacenamiento")
            else:
                print("   ⚠️  Archivo grande - Considera comprimir si es posible")
        
        total_co2_kg = carbon_kg
        if num_news > 0:
            storage = self.estimate_cloud_storage(num_news)
            total_co2_kg += storage['co2_total_kg']
        
        print("\n🌎 IMPACTO AMBIENTAL TOTAL:")
        total_co2_g = total_co2_kg * 1000
        print(f"   🌍 CO₂ total del proceso: {total_co2_g:.4f} gramos ({total_co2_kg:.6f} kg)")
        
        print("=" * 80 + "\n")


categorization_tracker = NewsCategorizationTracker()


def categorize_news(title: str, content: str = None, tracker: NewsCategorizationTracker = None) -> dict:
    """
    Categoriza una noticia usando GPT-4o-mini en TODAS las dimensiones:
    - Categoría ambiental (6 opciones)
    - Mapa dinámico (6 opciones + N/A)
    - Radar climático (3 opciones + N/A)
    - Radar indicador (métrica específica)
    - Recursos (2 opciones + N/A)
    """
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
    
    # Definir todas las categorías
    categories = {
        "Transiciones y transformaciones": "Agricultura regenerativa, economía circular, comunidades sostenibles, rewilding, soluciones basadas en la naturaleza",
        "Cambio global: policrisis": "Puntos de no retorno, pérdida de biodiversidad, degradación del suelo, crisis climática, límites planetarios",
        "Descarbonización": "Energía renovable, captura de carbono, transporte sostenible, movilidad urbana, transición justa",
        "Justicia ambiental climática": "Ecofeminismo, ética ecológica, conocimiento ecológico tradicional, transición justa, género y ambiente",
        "Cultura": "Educación climática, activismo juvenil, participación ciudadana, acción colectiva",
        "Crítica sistémica": "Greenwashing, crítica al desarrollo sostenible, transparencia climática, eco-ansiedad, economías alternativas, decrecimiento, desinformación climática"
    }
    
    mapas_dinamicos = [
        "Olas de calor",
        "Sequías",
        "Inundaciones",
        "Biodiversidad terrestre",
        "Biodiversidad marina",
        "Dispersión de CO2"
    ]
    
    # NOMBRES EXACTOS como aparecen en el portal
    radares_climaticos = {
        "Sistema socio económico": [
            "Migración neta",
            "Número de desastres naturales",
            "Población urbana",
            "Población total",
            "Población rural",
            "Población de hombres",
            "Población de mujeres",
            "PIB",
            "Importaciones",
            "Consumo de fertilizantes",
            "Consumo de petróleo",
            "Consumo de gas",
            "Exportaciones"
        ],
        "Sistema de la cultura y los estilos de vida": [
            "Vehículos registrados",
            "Tasas de suicidios 20 24 años - Tasas de suicidios 20-24 años",
            "Tasas de suicidio 25 34 años - Tasas de suicidio 25-34 años",
            "Tasas de suicidio 15 19 años - Tasas de suicidio 15-19 años",
            "Suicidios",
            "Consumo de energías renovables",
            "Índice de felicidad"
        ],
        "Sistema ambiental - Climático": [
            "Óxido de nitrogeno",
            "Variación de temperatura",
            "Temperatura mínima",
            "Temperatura máxima",
            "Superficie de nieve permanente",
            "Emisiones de metano",
            "Emisiones de dióxido de carbono",
            "Emisiones de GEI"
        ]
    }
    
    recursos = [
        "Documentos base sobre desinformación",
        "Ayuda para periodistas y docentes",
        "Infografías",
        "Libros recomendados"
    ]
    
    # Construir el prompt
    categories_text = "\n".join([f"- {key}: {desc}" for key, desc in categories.items()])
    mapas_text = "\n".join([f"- {mapa}" for mapa in mapas_dinamicos])
    
    # Construir texto de radares con sus indicadores
    radares_text = ""
    for radar_name, indicators in radares_climaticos.items():
        indicators_text = ", ".join(indicators)
        radares_text += f"- {radar_name}: {indicators_text}\n"
    
    recursos_text = "\n".join([f"- {recurso}" for recurso in recursos])
    
    system_prompt = f"""Eres un experto en temas ambientales y climáticos. Tu tarea es categorizar noticias en CINCO dimensiones:

1. CATEGORÍA AMBIENTAL (obligatorio si es relevante):
{categories_text}

2. MAPA DINÁMICO (OBLIGATORIO - busca conexiones):
{mapas_text}
IMPORTANTE: 
- "Biodiversidad terrestre" incluye: fauna, flora, bosques, especies terrestres, conservación de ecosistemas terrestres, parques nacionales, vida silvestre terrestre, caracoles terrestres, insectos, aves
- "Biodiversidad marina" incluye: océanos, mares, especies marinas, arrecifes, conservación marina, pesca, ecosistemas acuáticos, caracoles marinos, crustáceos, corales
- "Olas de calor" incluye: calor extremo, temperaturas altas récord, incendios forestales, sequías relacionadas con calor
- "Sequías" incluye: falta de agua, escasez hídrica, desertificación, estrés hídrico
- "Inundaciones" incluye: lluvias extremas, inundaciones, tormentas, huracanes, eventos climáticos extremos relacionados con agua
- "Dispersión de CO2" incluye: emisiones, contaminación del aire, calidad del aire, reducción de emisiones, descarbonización
REGLA: Siempre debes asignar el mapa MÁS RELACIONADO, incluso si la conexión es indirecta. Solo usa "N/A" si NO HAY absolutamente ninguna conexión con temas ambientales.

3. RADAR CLIMÁTICO (busca el más relacionado):
{radares_text}
REGLA: Asigna el radar más relevante. Usa los nombres EXACTOS: "Sistema socio económico", "Sistema de la cultura y los estilos de vida", o "Sistema ambiental - Climático". Solo usa "N/A" si la noticia no menciona ningún dato relacionado con estos sistemas.

4. RADAR INDICADOR (métrica específica dentro del radar seleccionado):
Selecciona UNA métrica de la lista del radar que elegiste. Usa el nombre EXACTO como aparece en la lista. Si no aplica ningún indicador específico, usa "N/A".

5. RECURSOS (solo para contenido educativo/informativo):
{recursos_text}
REGLA: Solo asigna si la noticia es específicamente sobre educación, desinformación, herramientas para periodistas/docentes. De lo contrario usa "N/A".

Evalúa si la noticia está relacionada con temas ambientales o climáticos. Si SÍ está relacionada, asígnala a UNA categoría ambiental. Si NO está relacionada, responde con "none" en category.

IMPORTANTE: 
- Para mapa_dinamico y radar_climatico, sé generoso en las conexiones. Busca relaciones indirectas y asigna la categoría MÁS CERCANA.
- Para radar_indicador, elige la métrica que mejor se relacione con el contenido de la noticia.
- CRÍTICO: Usa los nombres EXACTAMENTE como están escritos, incluyendo tildes, mayúsculas y puntuación.

Responde ÚNICAMENTE con un JSON válido en este formato:
{{
    "category": "nombre_categoria" o "none",
    "relevance_score": 0-10,
    "reasoning": "breve explicación en 1-2 líneas",
    "mapa_dinamico": "nombre del mapa" o "N/A",
    "radar_climatico": "nombre del radar EXACTO" o "N/A",
    "radar_indicador": "nombre del indicador EXACTO" o "N/A",
    "recursos": "tipo de recurso" o "N/A"
}}"""

    text_to_analyze = f"Título: {title}"
    if content:
        text_to_analyze += f"\n\nContenido: {content[:500]}..."
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text_to_analyze}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        if tracker:
            tracker.add_usage(response.usage)
        
        result = json.loads(response.choices[0].message.content)
        
        # Validar categoría
        if result.get("category") not in list(categories.keys()) + ["none"]:
            result["category"] = "none"
        
        # Asegurar que existan todos los campos
        result.setdefault("mapa_dinamico", "N/A")
        result.setdefault("radar_climatico", "N/A")
        result.setdefault("radar_indicador", "N/A")
        result.setdefault("recursos", "N/A")
        
        # ✨ VALIDACIÓN: Si hay radar_climatico, DEBE haber radar_indicador
        if result["radar_climatico"] != "N/A" and result["radar_indicador"] == "N/A":
            # Forzar selección del primer indicador del radar seleccionado
            radar_seleccionado = result["radar_climatico"]
            if radar_seleccionado in radares_climaticos:
                result["radar_indicador"] = radares_climaticos[radar_seleccionado][0]
                print(f"⚠️  Forzando indicador para {radar_seleccionado}: {result['radar_indicador']}")
        
        return result
    
    except Exception as e:
        print(f"❌ Error al categorizar: {e}")
        return {
            "category": "none",
            "relevance_score": 0,
            "reasoning": f"Error en API: {str(e)}",
            "mapa_dinamico": "N/A",
            "radar_climatico": "N/A",
            "radar_indicador": "N/A",
            "recursos": "N/A"
        }


def categorize_news_batch(news_list: list, tracker: NewsCategorizationTracker = None) -> list:
    """
    Categoriza un lote de noticias con todas las dimensiones.
    """
    categorized = []
    
    for i, news in enumerate(news_list):
        print(f"🔎 Categorizando noticia {i+1}/{len(news_list)}: {news.get('title', 'Sin título')[:60]}...")
        
        result = categorize_news(
            title=news.get('title', ''),
            content=news.get('content', None),
            tracker=tracker
        )
        
        news_copy = news.copy()
        news_copy['ai_category'] = result['category']
        news_copy['ai_relevance_score'] = result['relevance_score']
        news_copy['ai_reasoning'] = result['reasoning']
        news_copy['mapa_dinamico'] = result['mapa_dinamico']
        news_copy['radar_climatico'] = result['radar_climatico']
        news_copy['radar_indicador'] = result['radar_indicador']
        news_copy['recursos'] = result['recursos']
        
        if result['category'] != 'none':
            categorized.append(news_copy)
            print(f"   ✅ Categoría: {result['category']} (score: {result['relevance_score']})")
            print(f"   🗺️  Mapa dinámico: {result['mapa_dinamico']}")
            print(f"   📡 Radar climático: {result['radar_climatico']}")
            print(f"   📊 Radar indicador: {result['radar_indicador']}")
            print(f"   📚 Recursos: {result['recursos']}")
        else:
            print(f"   ⭕ Descartada (no relevante)")
    
    return categorized