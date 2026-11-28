"""Lanzador local para la exposición: levanta el laboratorio con una portada estilizada.

Uso (desde la raíz del repo):
    python demo/run_local.py            # http://127.0.0.1:5000/comunidad
Muestra el código de la rama actual: vulnerable en demo-comunidad,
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

PORTADA = (pathlib.Path(__file__).parent / "portada.html").read_text(encoding="utf-8")


def main():
    base = os.environ.get("LAB_DATA") or os.path.join(tempfile.gettempdir(), "lab_demo")
    os.makedirs(base, exist_ok=True)
    uploads = os.path.join(base, "uploads")
    app = create_app(os.path.join(base, "lab.db"), uploads)

    app.add_url_rule("/comunidad", "portada", lambda: PORTADA)
    app.add_url_rule("/demo", "portada_demo", lambda: PORTADA)
    app.add_url_rule("/demo/archivos", "demo_archivos",
                     lambda: jsonify(sorted(os.listdir(uploads))))

    print("Abre http://127.0.0.1:5000/comunidad")
    print(f"Archivos subidos: {uploads}")
    app.run(host="127.0.0.1", port=5000, debug=False)


if __name__ == "__main__":
    main()
