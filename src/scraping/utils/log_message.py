import os
import datetime        
import sys


def print_dynamic(msg: str) -> None:
    """Imprime msg en la misma línea, sobrescribiendo lo anterior."""
    sys.stdout.write(f"\r\033[K{msg}")
    sys.stdout.write(f"\r{msg}")
    sys.stdout.flush()

def log_message(message: str, log_path) -> None:
        """
        Escribe `message` en el archivo de log, anteponiendo un timestamp ISO.
        :param message: Texto a escribir en el log.
        """
        path = log_path
        # Asegurarnos de que existe el directorio
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # print_dynamic(f'Estado actual: {message}')
        print(f'Estado actual: {message}')
        timestamp = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")
    
        return log_message

def create_log_function(log_path):

    def log_message(message: str) -> None:
        """
        Escribe `message` en el archivo de log, anteponiendo un timestamp ISO.
        :param message: Texto a escribir en el log.
        """
        path = log_path
        # Asegurarnos de que existe el directorio
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print_dynamic(f'Estado actual: {message}')
        timestamp = datetime.datetime.now().isoformat(sep=" ", timespec="seconds")
        with open(path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {message}\n")
    
    return log_message
