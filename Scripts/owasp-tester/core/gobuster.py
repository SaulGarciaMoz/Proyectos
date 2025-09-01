import subprocess
import sys, re
from pwn import log

# Función para eliminar secuencias ANSI de la salida
def remove_ansi_sequences(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)

# Función para ejecutar Gobuster
def run_gobuster(url, wordlist_path):
    # Definir el comando de Gobuster
    command = [
        "gobuster", "dir", 
        "-u", url, 
        "-w", wordlist_path, 
        "-t", "50",
        "--timeout", "5s",
        "-b", "301,302,307,403,404",  # Filtrar por códigos de estado HTTP  
    ]

    Prog_buster = log.progress("Ejecutando Gobuster...")

    try:
        # Ejecutar el comando de Gobuster y capturar la salida
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        if result.returncode == 0:
            Prog_buster.success("Gobuster ejecutado correctamente")
            return result.stdout
        else:
            Prog_buster.failure("Error al ejecutar Gobuster")
            print(f"Error al ejecutar Gobuster: {result.stderr}")
            return None

    except Exception as e:
        Prog_buster.failure(f"Ocurrió un error: {e}")
        return None


# Usar la función
if __name__ == "__main__":
    url = sys.argv[1]  
    wordlist_path = "/usr/share/wordlists/dirb/common.txt"  
    gobuster_output = run_gobuster(url, wordlist_path)
    cleaned_output = remove_ansi_sequences(gobuster_output)

    if cleaned_output: 
        print("Directorios en contrados:")
        print(cleaned_output)
