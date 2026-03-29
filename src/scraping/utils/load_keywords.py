import os
from pathlib import Path

def load_keywords(txt_path: str):
    """
    Carga keywords desde un archivo de texto.
    Mantiene compatibilidad con el sistema existente.
    """
    with open(txt_path, 'r', encoding='utf-8') as f:
        keywords_list = [line.strip() for line in f if line.strip()]
    return keywords_list

def load_multiple_keywords(keywords_dir: str):
    """
    Carga keywords desde múltiples archivos en un directorio.
    
    Args:
        keywords_dir (str): Ruta al directorio con archivos de keywords
        
    Returns:
        dict: Diccionario con {categoria: [lista_de_keywords]}
    """
    categories = {}
    keywords_path = Path(keywords_dir)
    
    if not keywords_path.exists():
        raise FileNotFoundError(f"El directorio {keywords_dir} no existe")
    
    # Mapeo de archivos a nombres de categoría
    category_files = {
        'transiciones_transformaciones.txt': 'transiciones_transformaciones',
        'cambio_global_policrisis.txt': 'cambio_global_policrisis', 
        'descarbonizacion.txt': 'descarbonizacion',
        'justicia_ambiental_climatica.txt': 'justicia_ambiental_climatica',
        'cultura.txt': 'cultura',
        'critica_sistemica.txt': 'critica_sistemica'
    }
    
    for filename, category_name in category_files.items():
        file_path = keywords_path / filename
        
        if file_path.exists():
            categories[category_name] = load_keywords(str(file_path))
            print(f"Cargadas {len(categories[category_name])} keywords para {category_name}")
        else:
            print(f"Archivo no encontrado: {filename}")
            categories[category_name] = []
    
    return categories

def get_category_info():
    """
    Retorna información sobre las categorías disponibles.
    
    Returns:
        dict: Información de categorías con descripción y archivo
    """
    return {
        'transiciones_transformaciones': {
            'nombre': 'Transiciones y Transformaciones',
            'archivo': 'transiciones_transformaciones.txt',
            'descripcion': 'Agricultura regenerativa, economía circular, comunidades sostenibles'
        },
        'cambio_global_policrisis': {
            'nombre': 'Cambio Global Policrisis', 
            'archivo': 'cambio_global_policrisis.txt',
            'descripcion': 'Puntos de no retorno, pérdida de biodiversidad, crisis climática'
        },
        'descarbonizacion': {
            'nombre': 'Descarbonización',
            'archivo': 'descarbonizacion.txt', 
            'descripcion': 'Energía renovable, captura de carbono, transporte sostenible'
        },
        'justicia_ambiental_climatica': {
            'nombre': 'Justicia Ambiental y Climática',
            'archivo': 'justicia_ambiental_climatica.txt',
            'descripcion': 'Ecofeminismo, ética ecológica, transición justa'
        },
        'cultura': {
            'nombre': 'Cultura',
            'archivo': 'cultura.txt',
            'descripción': 'Educación climática, activismo juvenil, participación ciudadana'
        },
        'critica_sistemica': {
            'nombre': 'Crítica Sistémica',
            'archivo': 'critica_sistemica.txt',
            'descripcion': 'Greenwashing, ecoansiedad, desinformación climática'
        }
    }