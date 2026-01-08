from flask import render_template, make_response
from concurrent.futures import ThreadPoolExecutor

from services.gpsgate import GpsGateService


class TemperatureReportService:

    def __init__(self):
        self.gpsgate = GpsGateService()

    # =============================================================
    # 🔵 VISTA HTML (VENTANA EMERGENTE CON CHART.JS)
    # =============================================================
    def generate_html_view(self, user_ids, from_date, to_date):
        patentes = self.gpsgate.get_patentes()
        patente_map = {p["user_id"]: p["surname"] for p in patentes}

        def fetch(user_id):
            dispositivo = patente_map.get(user_id, f"ID {user_id}")
            data = self.gpsgate.get_temperaturas_rango(user_id, from_date, to_date)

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

        html = render_template(
            "reports/temperature_report_download.html",
            desde=from_date,
            hasta=to_date,
            graficos=graficos,
            export_mode=False
        )

        response = make_response(html)
        response.headers["Content-Type"] = "text/html; charset=utf-8"
        return response
