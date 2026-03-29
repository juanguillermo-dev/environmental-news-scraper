import re
import json
import pandas as pd
from datetime import datetime

def export_json_to_df(json_txt: str):
    json_text = re.sub(r'^```json|```$', '', json_txt, flags=re.MULTILINE).strip()
    texto_sin_comentarios = re.sub(r'^\s*\/\/.*', '', json_text, flags=re.MULTILINE)
    texto_limpio = texto_sin_comentarios.replace('\t', ' ').replace('\r', '').replace('\n', ' ')
    texto_limpio = re.sub(r' +', ' ', texto_limpio)

    try:
        my_dict = json.loads(texto_limpio)
        df = pd.DataFrame([my_dict])

        # 🔹 NUEVO: Crear fecha completa en formato legible en español
        if "date" in df.columns:
            try:
                parsed_date = pd.to_datetime(df["date"], errors="coerce")
                
                # Mapeo de meses en español
                meses_es = {
                    1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril',
                    5: 'mayo', 6: 'junio', 7: 'julio', 8: 'agosto',
                    9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'
                }
                
                # Crear fecha completa en formato: "15 de septiembre de 2025"
                if not parsed_date.isna().all():
                    dia = parsed_date.dt.day.iloc[0]
                    mes = parsed_date.dt.month.iloc[0]
                    año = parsed_date.dt.year.iloc[0]
                    
                    fecha_completa = f"{dia} de {meses_es[mes]} de {año}"
                    df["fecha_completa"] = fecha_completa
                else:
                    df["fecha_completa"] = None
                    
            except Exception as e:
                print(f"⚠️ Error al procesar fecha: {e}")
                df["fecha_completa"] = None

        # Asegurar que 'content' tenga las nuevas secciones si vienen planas
        if isinstance(df.get("content", ""), str):
            try:
                # Intentar parsear como diccionario
                possible_json = eval(df["content"].iloc[0])
                if isinstance(possible_json, dict):
                    df["content"] = [possible_json]
            except Exception:
                pass

        return df

    except json.JSONDecodeError as e:
        err_start = max(e.pos - 30, 0)
        err_end = min(e.pos + 30, len(texto_limpio) - 1)
        raise Exception(
            f"Error al decodificar JSON: {e}\nTexto problemático: '{texto_limpio[err_start:err_end]}'"
        )