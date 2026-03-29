import os

def file_in_sibling_folder(folder:str, file:str):
        base_dir = os.path.dirname(__file__)  # Directorio del script actual
        result = os.path.join(base_dir, "..", folder, file)
        result = os.path.abspath(result)
        return result