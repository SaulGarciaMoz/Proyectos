"""
app.py — Servidor Flask de RutaFlex
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from rutas import Ruta, Terminal
from motor_inferencia import BaseDeHechos, MotorInferencia

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

rutas = {
    "A": Ruta("A", "Ruta Norte",   ocupacion=22.0),
    "B": Ruta("B", "Ruta Oriente", ocupacion=35.0),
    "C": Ruta("C", "Ruta Sur",     ocupacion=58.0),
}
terminal = Terminal()
hechos = BaseDeHechos(rutas=rutas, terminal=terminal, umbral=75.0)
motor = MotorInferencia(hechos)
motor.estado_consola()


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/estado", methods=["GET"])
def estado():
    return jsonify({
        "rutas": {rid: r.to_dict() for rid, r in hechos.rutas.items()},
        "terminal": hechos.terminal.to_dict(),
        "motor": hechos.snapshot(),
        "historial": hechos.decisiones[-10:],
    })


@app.route("/actualizar", methods=["POST"])
def actualizar():
    data = request.get_json()
    if "umbral" in data:
        motor.actualizar_umbral(float(data["umbral"]))
    for ruta_id, ocupacion in data.items():
        if ruta_id in hechos.rutas:
            hechos.rutas[ruta_id].actualizar_ocupacion(float(ocupacion))
    motor.estado_consola()
    decisiones = motor.ejecutar_ciclo()
    return jsonify({
        "ok": True,
        "decisiones": decisiones,
        "estado": {rid: r.to_dict() for rid, r in hechos.rutas.items()},
        "terminal": hechos.terminal.to_dict(),
    })


@app.route("/simular_hora_pico", methods=["POST"])
def simular_hora_pico():
    """
    Recibe los valores exactos del frontend, los aplica tal cual
    y corre el motor. No modifica ningún valor.
    """
    print("\n[APP] Ejecutando motor con valores actuales...")

    data = request.get_json() or {}

    # Aplicar exactamente lo que manda el frontend, sin cambiar nada
    for ruta_id, valor in data.items():
        if ruta_id in hechos.rutas:
            hechos.rutas[ruta_id].actualizar_ocupacion(float(valor))
            print(f"[APP]   Ruta {ruta_id}: {float(valor):.0f}%")

    motor.estado_consola()
    decisiones = motor.ejecutar_ciclo()
    print(f"[APP] Motor ejecutado — {len(decisiones)} decisiones")

    return jsonify({
        "ok": True,
        "decisiones": decisiones,
        "estado": {rid: r.to_dict() for rid, r in hechos.rutas.items()},
        "terminal": hechos.terminal.to_dict(),
        "motor": hechos.snapshot(),
    })


@app.route("/historial", methods=["GET"])
def historial():
    return jsonify({
        "total": len(hechos.decisiones),
        "decisiones": hechos.decisiones,
    })


@app.route("/reset", methods=["POST"])
def reset():
    global rutas, terminal, hechos, motor
    print("\n[APP] Reiniciando sistema...")
    rutas = {
        "A": Ruta("A", "Ruta Norte",   ocupacion=22.0),
        "B": Ruta("B", "Ruta Oriente", ocupacion=35.0),
        "C": Ruta("C", "Ruta Sur",     ocupacion=58.0),
    }
    terminal = Terminal()
    hechos = BaseDeHechos(rutas=rutas, terminal=terminal, umbral=75.0)
    motor = MotorInferencia(hechos)
    print("[APP] Sistema reiniciado")
    return jsonify({"ok": True})


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  RutaFlex — Sistema Basado en Conocimiento")
    print("  Saul Alberto Gracia Mozqueda · CUCEI · UDG")
    print("="*55)
    print("  Servidor corriendo en: http://localhost:5000")
    print("  Presiona Ctrl+C para detener")
    print("="*55 + "\n")
    app.run(debug=True, port=5000)
