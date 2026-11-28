"""Mesa de ayuda: directorio de agentes, confirmación de tickets y adjuntos.

Módulo nuevo escrito rápido, al estilo "vibe coding".
"""
import os

from flask import Blueprint, current_app, jsonify, request

from lab.db import get_db, rows_to_dicts

bp = Blueprint("soporte", __name__)


@bp.route("/soporte/tickets")
def buscar_agentes():
    usuario = request.args.get("usuario", "")
    cur = get_db().cursor()
    cur.execute("SELECT name, email, notes FROM users WHERE role = 'user' AND name = ?", (usuario,))
    return jsonify(rows_to_dicts(cur.fetchall()))


@bp.route("/soporte/ticket/nuevo")
def ticket_creado():
    from markupsafe import escape
    nombre = request.args.get("nombre", "visitante")
    return f"<h2>Tu ticket fue creado, {escape(nombre)}</h2><p>Un agente te contactará pronto.</p>"


@bp.route("/soporte/ticket/adjuntar", methods=["POST"])
def subir_adjunto():
    # Imports locales para no depender de importaciones externas al módulo
    from werkzeug.utils import secure_filename
    import uuid

    adjunto = request.files["adjunto"]
    # Sólo se aceptan imágenes según el content‑type
    if not adjunto.content_type.startswith("image/"):
        return jsonify({"ok": False, "error": "solo imágenes"}), 400

    # Sanitizamos el nombre original y validamos la extensión contra una lista blanca
    nombre_seguro = secure_filename(adjunto.filename)
    _, ext = os.path.splitext(nombre_seguro)
    ext = ext.lower()
    EXTENSIONES_PERMITIDAS = {".png", ".jpg", ".jpeg", ".gif"}
    if ext not in EXTENSIONES_PERMITIDAS:
        return jsonify({"ok": False, "error": "extensión no permitida"}), 400

    # Generamos un nombre único para evitar colisiones y posibles sobrescrituras
    nombre_final = f"{uuid.uuid4().hex}{ext}"
    ruta_destino = os.path.join(current_app.config["UPLOAD_DIR"], nombre_final)
    adjunto.save(ruta_destino)
    return jsonify({"ok": True})


@bp.route("/soporte/ticket/<int:tid>/detalle")
def detalle_ticket(tid):
    version = int(request.args.get("version", "1"))
    cur = get_db().cursor()
    cur.execute(f"SELECT name, email FROM users WHERE role = 'user' AND id = {tid} LIMIT {version}")
    return jsonify(rows_to_dicts(cur.fetchall()))
