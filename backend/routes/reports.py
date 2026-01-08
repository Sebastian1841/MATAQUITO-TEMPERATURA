from flask import Blueprint, request, jsonify, make_response, url_for
from services.reports.temperature_report import TemperatureReportService
from playwright.sync_api import sync_playwright

bp = Blueprint("reports", __name__)

# ============================================================
# 🔵 VISTA HTML (Pestaña emergente)
# ============================================================
@bp.route("/reports/temperatures/view", methods=["GET"])
def view_temperature_report():
    try:
        user_ids = request.args.getlist("user_ids")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        # Validación
        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # Convertir IDs a int
        user_ids = [int(u) for u in user_ids]

        report_service = TemperatureReportService()

        return report_service.generate_html_view(
            user_ids=user_ids,
            from_date=from_date,
            to_date=to_date
        )

    except ValueError:
        return jsonify({"error": "user_ids deben ser numéricos"}), 400
    except Exception as e:
        print("ERROR VIEW REPORT:", e)
        return jsonify({"error": "Error interno en el servidor"}), 500


# ============================================================
# 🔥 DESCARGA PDF CON CHROME HEADLESS
# ============================================================
@bp.route("/reports/temperatures/pdf", methods=["GET"])
def download_temperature_pdf():
    try:
        user_ids = request.args.getlist("user_ids")
        from_date = request.args.get("from_date")
        to_date = request.args.get("to_date")

        if not user_ids or not from_date or not to_date:
            return jsonify({"error": "Parámetros requeridos"}), 400

        # =======================================================
        # 🔗 Construir URL REAL accesible desde Playwright
        # =======================================================
        preview_url = (
            "http://127.0.0.1:5000"
            + url_for(
                "reports.view_temperature_report",
                user_ids=user_ids,
                from_date=from_date,
                to_date=to_date,
                _external=False
            )
        )

        pdf_bytes = None

        # ============================
        #  HEADLESS CHROMIUM
        # ============================
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Cargar la página con Chart.js real
            page.goto(preview_url)

            # Esperar que la página realmente termine
            page.wait_for_load_state("networkidle")

            # asegurar que los charts dibujen
            page.wait_for_timeout(1200)

            # Generar PDF idéntico al HTML
            pdf_bytes = page.pdf(
                format="A4",
                print_background=True,
                margin={
                    "top": "10mm",
                    "right": "10mm",
                    "bottom": "10mm",
                    "left": "10mm"
                }
            )

            browser.close()

        response = make_response(pdf_bytes)
        response.headers["Content-Type"] = "application/pdf"
        response.headers["Content-Disposition"] = (
            "attachment; filename=reporte_temperaturas.pdf"
        )
        return response

    except Exception as e:
        print("ERROR PDF REPORT:", e)
        return jsonify({"error": "Error interno al generar PDF"}), 500
