"""Lanzador local para la exposición: levanta el laboratorio con portadas estilizadas.

Uso (desde la raíz del repo):
    python demo/run_local.py
    http://127.0.0.1:5000/comunidad   (directorio de la comunidad)
    http://127.0.0.1:5000/soporte     (mesa de ayuda)
Muestra el código de la rama actual: vulnerable en demo-soporte,
corregido después de aplicar las sugerencias de secfix.
"""
import os
import pathlib
import sys
import tempfile

from flask import jsonify

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lab.app import create_app  # noqa: E402

DEMO_DIR = pathlib.Path(__file__).parent
PORTADA_COMUNIDAD = (DEMO_DIR / "portada.html").read_text(encoding="utf-8")
PORTADA_SOPORTE = (DEMO_DIR / "portada_soporte.html").read_text(encoding="utf-8")


def main():
    base = os.environ.get("LAB_DATA") or os.path.join(tempfile.gettempdir(), "lab_demo")
    os.makedirs(base, exist_ok=True)
    uploads = os.path.join(base, "uploads")
    app = create_app(os.path.join(base, "lab.db"), uploads)

    app.add_url_rule("/comunidad", "portada_comunidad", lambda: PORTADA_COMUNIDAD)
    app.add_url_rule("/demo", "portada_demo", lambda: PORTADA_COMUNIDAD)
    app.add_url_rule("/soporte", "portada_soporte", lambda: PORTADA_SOPORTE)
    app.add_url_rule("/demo/archivos", "demo_archivos",
                     lambda: jsonify(sorted(os.listdir(uploads))))

    print("Abre http://127.0.0.1:5000/comunidad  o  http://127.0.0.1:5000/soporte")
    print(f"Archivos subidos: {uploads}")
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    main()
