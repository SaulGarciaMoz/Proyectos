#!/usr/bin/python3

from pwn import log
from urllib.parse import urlparse
import  sys, nmap, socket

# Función escaneo de puertos
def Nmap_Ports(target):

    parsed_url = urlparse(target)
    host = parsed_url.netloc if parsed_url.netloc else target

    try:
        ip = socket.gethostbyname(host)
        print(f"\nResolviendo IP para {host}: {ip} \n")
    except socket.gaierror as e:
        log.error(f"Error al obtener la IP de {host}: {e}")
        sys.exit(1)

    # Fase 1: Descubrimiento de puertos
    discover_options = "-p- --open -sS -n -Pn --min-rate 5000"
    scanner = nmap.PortScanner()
    Prog_nmap = log.progress("Escaneando todos los puertos...")

    try:
        scanner.scan(ip, arguments=discover_options)
        open_ports = []

        for host in scanner.all_hosts():
            if 'tcp' in scanner[host]:
                Prog_nmap.success("\n   [+]Puertos descubiertos exitosamente")
                for port in scanner[host]['tcp']:
                    if scanner[host]['tcp'][port]['state'] == 'open':
                        open_ports.append(str(port))
    except Exception as e:
        Prog_nmap.failure(f"[-]Error durante el escaneo de puertos: {e}")
        return

    if not open_ports:
        print("[!] No se encontraron puertos abiertos.")
        return

    print(f"\n[+] Puertos abiertos: {', '.join(open_ports)}")

    # Fase 2: Detección de versiones en los puertos abiertos
    version_options = f"-p {','.join(open_ports)} -sCV -n -Pn"
    version_scan = nmap.PortScanner()
    Prog_version = log.progress("Escaneando versiones en puertos abiertos...")

    try:
        version_scan.scan(ip, arguments=version_options)
        for host in version_scan.all_hosts():
            print(f"\nHost: {host}")
            if 'tcp' in version_scan[host]:
                Prog_version.success(f"\n\nEscaneo de versiones completado")
                for port in version_scan[host]['tcp']:
                    info = version_scan[host]['tcp'][port]
                    print(f"\nPuerto: {port}")
                    print(f"  Estado: {info['state']}")
                    print(f"  Servicio: {info.get('name', 'Desconocido')}")
                    print(f"  Versión: {info.get('product', 'No detectada')} {info.get('version', '')}")
                    print(f"  Extra: {info.get('extrainfo', 'N/A')}")
            else:
                print("No se encontró información de versiones.")
    except Exception as e:
        Prog_version.failure(f"Error en escaneo de versiones: {e}")