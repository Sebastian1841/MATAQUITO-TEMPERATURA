from flask import render_template, make_response
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64

from services.gpsgate import GpsGateService


class TemperatureReportService:

    def __init__(self):
        self.gpsgate = GpsGateService()

    # =============================================================
    # 🔹 CARGAR LOGO EN BASE64 (ROBUSTO PARA PDF / SERVIDOR)
    # =============================================================
    def _load_logo_base64(self):
        logo_path = Path("static/imgs/logo4.png")
        return base64.b64encode(logo_path.read_bytes()).decode("utf-8")

    # =============================================================
    # 🔵 VISTA HTML (WEB o PDF SEGÚN export_mode)
    # =============================================================
    def generate_html_view(
        self,
        user_ids,
        from_date,
        to_date,
        export_mode=False   # 👈 CAMBIO CLAVE
    ):
        patentes = self.gpsgate.get_patentes()
        patente_map = {p["user_id"]: p["surname"] for p in patentes}

        def fetch(user_id):
            dispositivo = patente_map.get(user_id, f"ID {user_id}")
            data = self.gpsgate.get_temperaturas_rango(
                user_id,
                from_date,
                to_date
            )

            if not data:
                return None

            fechas = [r["fecha_hora"][:16] for r in data]
            t1 = [r["temperatura_1"] for r in data]
            t2 = [r["temperatura_2"] for r in data]

            min_len = min(len(fechas), len(t1), len(t2))
            fechas = fechas[:min_len]
            t1 = t1[:min_len]
            t2 = t2[:min_len]

            return {
                "dispositivo": dispositivo,
                "fechas": fechas,
                "t1": t1,
                "t2": t2
            }

        with ThreadPoolExecutor(max_workers=6) as executor:
            results = executor.map(fetch, user_ids)

        graficos = [r for r in results if r]

        if not graficos:
            html = "<h2>No hay datos disponibles para el rango solicitado</h2>"
            response = make_response(html)
            response.headers["Content-Type"] = "text/html; charset=utf-8"
            return response

        # =========================================================
        # 🔹 RENDER TEMPLATE (LOGO + EXPORT_MODE)
        # =========================================================
        html = render_template(
            "reports/temperature_report_download.html",
            desde=from_date,
            hasta=to_date,
            graficos=graficos,
            export_mode=export_mode,
            logo=self._load_logo_base64()   # 👈 ESTO HACE QUE EL LOGO APAREZCA
        )

        response = make_response(html)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        return response
