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
    cur.execute(f"SELECT name, email, notes FROM users WHERE role = 'user' AND name = '{usuario}'")
    return jsonify(rows_to_dicts(cur.fetchall()))


@bp.route("/soporte/ticket/nuevo")
def ticket_creado():
    nombre = request.args.get("nombre", "visitante")
    return f"<h2>Tu ticket fue creado, {nombre}</h2><p>Un agente te contactará pronto.</p>"


@bp.route("/soporte/ticket/adjuntar", methods=["POST"])
def subir_adjunto():
    adjunto = request.files["adjunto"]
    if not adjunto.content_type.startswith("image/"):
        return jsonify({"ok": False, "error": "solo imágenes"}), 400
    adjunto.save(os.path.join(current_app.config["UPLOAD_DIR"], adjunto.filename))
    return jsonify({"ok": True})


@bp.route("/soporte/ticket/<int:tid>/detalle")
def detalle_ticket(tid):
    version = int(request.args.get("version", "1"))
    cur = get_db().cursor()
    cur.execute(f"SELECT name, email FROM users WHERE role = 'user' AND id = {tid} LIMIT {version}")
    return jsonify(rows_to_dicts(cur.fetchall()))
