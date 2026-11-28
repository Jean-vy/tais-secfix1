"""Página de comunidad: directorio de miembros, bienvenida y foto de avatar.

Módulo nuevo escrito rápido, al estilo "vibe coding".
"""
import os

from flask import Blueprint, current_app, jsonify, request

from lab.db import get_db, rows_to_dicts

bp = Blueprint("comunidad", __name__)


@bp.route("/comunidad/miembros")
def buscar_miembros():
    q = request.args.get("q", "")
    cur = get_db().cursor()
    cur.execute(
        "SELECT name, email, notes FROM users WHERE role = 'user' AND name LIKE ?",
        (f"%{q}%",)
    )
    return jsonify(rows_to_dicts(cur.fetchall()))


@bp.route("/comunidad/bienvenida")
def bienvenida():
    from markupsafe import escape
    nombre = request.args.get("nombre", "amigo")
    nombre_esc = escape(nombre)
    return f"<h1>Hola {nombre_esc}, bienvenido a la comunidad</h1><p>Gracias por unirte.</p>"


@bp.route("/comunidad/avatar", methods=["POST"])
def subir_avatar():
    from werkzeug.utils import secure_filename
    import uuid
    archivo = request.files["avatar"]
    if not archivo.content_type.startswith("image/"):
        return jsonify({"ok": False, "error": "solo imágenes"}), 400
    # sanitizar nombre y validar extensión
    filename = secure_filename(archivo.filename)
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    PERMITIDAS = {".png", ".jpg", ".jpeg", ".gif"}
    if ext not in PERMITIDAS:
        return jsonify({"ok": False, "error": "extensión no permitida"}), 400
    # generar nombre único para evitar colisiones y path traversal
    unique_name = f"{uuid.uuid4().hex}{ext}"
    ruta = os.path.join(current_app.config["UPLOAD_DIR"], unique_name)
    archivo.save(ruta)
    return jsonify({"ok": True})


@bp.route("/comunidad/miembro/<int:uid>")
def ver_miembro(uid):
    limite = int(request.args.get("limite", "5"))
    cur = get_db().cursor()
    cur.execute(f"SELECT name, email FROM users WHERE role = 'user' AND id = {uid} LIMIT {limite}")
    return jsonify(rows_to_dicts(cur.fetchall()))
