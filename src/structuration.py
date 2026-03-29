import os
from openai import OpenAI
import pandas as pd
from dotenv import load_dotenv
from scraping.utils import export_json_to_df


def process_new(client, contexto, prompt):
    """Envía un prompt a la API de OpenAI y retorna la respuesta como texto JSON."""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": contexto + "\n\nIMPORTANTE: Responde ÚNICAMENTE con JSON válido, sin texto adicional. Presta MÁXIMA atención a la ortografía, acentuación y puntuación en español."
                },
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"


def structure_new(new):
    """Aplica el modelo LLM a una noticia para estructurarla en formato tabular."""
    load_dotenv()
    key = os.getenv("OPENAI_API_KEY")
    client = OpenAI(api_key=key)

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    context_prompt_path = os.path.join(BASE_DIR, "prompts", "context_noticia.txt")
    user_prompt_path = os.path.join(BASE_DIR, "prompts", "prompt_simple.txt")

    if not os.path.exists(context_prompt_path):
        raise FileNotFoundError(f"No se encontró el archivo: {context_prompt_path}")
    if not os.path.exists(user_prompt_path):
        raise FileNotFoundError(f"No se encontró el archivo: {user_prompt_path}")

    # Extrae los campos relevantes de la noticia
    title = new.get("title", "")
    author = new.get("author", "")
    date = new.get("date", "")
    content = new.get("content", "")
    url = new.get("url", "")

    # Carga los prompts
    with open(context_prompt_path, "r", encoding="utf-8") as archivo:
        context = archivo.read()
    with open(user_prompt_path, "r", encoding="utf-8") as archivo:
        prompt_header = archivo.read()

    # Construcción del prompt
    parts = [
        f"Título: {title}",
        f"Autor: {author}",
        f"Fecha: {date}",
        f"URL: {url}",
        "",
        content
    ]
    prompt_body = "\n".join(parts)
    prompt = prompt_header + "\n" + prompt_body

    # Llamada al modelo
    res_json = process_new(client, context, prompt)
    noticia = export_json_to_df(res_json)

    # Limpieza y estructura final
    if not noticia.empty:
        # ❌ ELIMINAR COLUMNAS NO DESEADAS
        columns_to_remove = [
            "keyword", 
            "keyword_definition", 
            "keyword_original", 
            "date",
            "contexto", 
            "processed_timestamp"
        ]
        
        for col in columns_to_remove:
            if col in noticia.columns:
                noticia.drop(columns=[col], inplace=True, errors="ignore")

        # ✨ Descomponer 'content' en columnas individuales
        if "content" in noticia.columns:
            content_val = noticia["content"].iloc[0]
            if isinstance(content_val, dict):
                for key, value in content_val.items():
                    noticia[f"content_{key}"] = value
                noticia.drop(columns=["content"], inplace=True)
            elif isinstance(content_val, str):
                try:
                    content_dict = eval(content_val)
                    if isinstance(content_dict, dict):
                        for key, value in content_dict.items():
                            noticia[f"content_{key}"] = value
                        noticia.drop(columns=["content"], inplace=True)
                except:
                    pass

        # ✨ Descomponer 'cultural_info' en columnas individuales
        if "cultural_info" in noticia.columns:
            cultural_val = noticia["cultural_info"].iloc[0]
            if isinstance(cultural_val, dict):
                for key, value in cultural_val.items():
                    noticia[f"cultural_{key}"] = value
                noticia.drop(columns=["cultural_info"], inplace=True)
            elif isinstance(cultural_val, str):
                try:
                    cultural_dict = eval(cultural_val)
                    if isinstance(cultural_dict, dict):
                        for key, value in cultural_dict.items():
                            noticia[f"cultural_{key}"] = value
                        noticia.drop(columns=["cultural_info"], inplace=True)
                except:
                    pass

    return noticia