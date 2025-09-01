# ai/analyzer.py

def analyze_response(response_text, status_code, test_type):
    """
    Analiza el contenido de una respuesta HTTP para detectar posibles vulnerabilidades
    según el tipo de prueba realizado (sqli, xss, etc.).
    """
    response_text = response_text.lower()
    vulnerable = False
    evidence = ""

    if test_type == "sqli":
        patrones = [
            "you have an error in your sql syntax",
            "warning: mysql",
            "unclosed quotation mark",
            "syntax error",
            "sqlstate",
            "fatal error",
            "near '",  # errores de SQLite
        ]

    elif test_type == "xss":
        patrones = [
            "<script>alert(",
            "<svg/onload=",
            "<img src=",
            "alert(1)",
        ]

    else:
        patrones = []

    for p in patrones:
        if p in response_text:
            vulnerable = True
            evidence = p
            break

    return {
        "vulnerable": vulnerable,
        "type": test_type,
        "evidence": evidence if vulnerable else "Ninguna coincidencia"
    }
