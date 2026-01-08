from flask import Blueprint, request, jsonify
from services.gpsgate import GpsGateService

bp = Blueprint("temperature", __name__)
gps = GpsGateService()

# =========================
# PATENTES
# =========================
@bp.route("/patentes", methods=["GET"])
def patentes():
    return jsonify(gps.get_patentes())


# =========================
# HISTÓRICO POR RANGO
# =========================
@bp.route("/temperaturas", methods=["GET"])
def temperaturas():
    user_id = request.args.get("user_id")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    if not user_id or not from_date or not to_date:
        return jsonify({"error": "Parámetros requeridos"}), 400

    data = gps.get_temperaturas_rango(
        int(user_id),
        from_date,
        to_date
    )

    return jsonify(data)


# =========================
# TIEMPO REAL (HOY / ÚLTIMO TRACK)
# =========================
@bp.route("/temperaturas/actual", methods=["GET"])
def temperaturas_actual():
    """
    Devuelve la última temperatura disponible por patente.
    NO usa Date.
    """
    data = gps.get_temperaturas_actuales()
    return jsonify(data)
