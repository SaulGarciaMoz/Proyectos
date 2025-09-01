from ai.analyzer import analyze_response

# Simular una respuesta de error de SQL
simulada = """
<html>
    <body>
        <h1>Internal Server Error</h1>
        <p>You have an error in your SQL syntax near 'OR 1=1--'</p>
    </body>
</html>
"""

resultado = analyze_response(simulada, 500, "sqli")

if resultado["vulnerable"]:
    print(f"[!] Vulnerabilidad detectada: {resultado['type']}")
    print(f"    Evidencia: {resultado['evidence']}")
else:
    print("[*] No se detectó ninguna vulnerabilidad.")
