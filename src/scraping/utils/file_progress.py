import os

def read_progress(log_path:str, log_message, process_label:str):
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            txt_str = f.read().strip()
            start_keyword_idx = int(txt_str) if len(txt_str) > 0 else 0
            log_message(f'Se reanudó el proceso "{process_label}" en paso número {start_keyword_idx+1}')
            return start_keyword_idx
    else:
        log_message(f'No se encontró ningún archivo de progreso, se inicia desde cero el proceso "{process_label}"')
        start_keyword_idx = 0
        return start_keyword_idx
    
def update_progress(new_progress:str, log_path:str, log_message, process_label:str):
    with open(log_path, "w") as f:
        f.write(new_progress)  # Guarda el próximo índice a procesar
        log_message(f'Salvando progreso de "{process_label}": {new_progress}')