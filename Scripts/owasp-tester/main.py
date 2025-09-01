from core.portscanner import Nmap_Ports
from core.gobuster import run_gobuster
from core.sqlscan import scan_sqli
import sys, signal, requests

def def_handler(sig, frame):
    print("\n[!] Detección de interrupción del programa...\n")
    sys.exit(1)

signal.signal(signal.SIGINT, def_handler)

# Validar las entradas
#if os.geteuid() != 0:
#   print("\n[!] Este script requiere permisos de administrador!\n ")
#   sys.exit(1)


def main():
    
    if len(sys.argv) != 2:
        print("Uso: python3 main.py <URL>")
        sys.exit(1)

    # Validar la URL
    
    url = sys.argv[1]
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print(f"[!] El sitio respondió con código {response.status_code}")
            sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"\n[!] Error al realizar la solicitud HTTP: {e}")
        sys.exit(1)


    print("\n[+] Iniciando escaneo de puertos...")
    Nmap_Ports(url)

    print("\n[+] Iniciando escaneo de directorios (Gobuster)...")
    wordlist = "/usr/share/wordlists/dirb/common.txt"  # Cambia esto a la ruta de tu wordlist
    output = run_gobuster(url, wordlist)

    if output:
        print("\n[+] Rutas encontradas:")
        for line in output.splitlines():
            print(f" - {line}")
    else:
        print("[!] No se encontraron rutas o falló Gobuster.")


    print("\n[+] Iniciando escaneo de inyección SQL...")
    for line in output.splitlines():
        if "?" in line:
            # Inyección en parámetro existente
            print(f"[+] Probando SQLi en ruta con parámetros: {line}")
            scan_sqli(url + line)
        elif line.endswith((".php", ".asp", ".aspx", ".jsp")):
            # Inyección forzada con advertencia
            print(f"[*] Ruta sin parámetros, inyección forzada en: {line}")
            scan_sqli(url)  # usando tus parámetros típicos como 'id'
        else:
            # Ignorar estáticos o irrelevantes
            print(f"[-] Ignorada: {line}")


if __name__ == "__main__":
    
    main()
