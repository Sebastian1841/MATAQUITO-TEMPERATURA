from flask import Flask
from dotenv import load_dotenv
from flask_cors import CORS

# 🔴 IMPORTANTE: Matplotlib en modo servidor (PDF / imágenes)
import matplotlib
matplotlib.use("Agg")

from routes.temperature import bp as temperature_bp
from routes.reports import bp as reports_bp

load_dotenv()

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates"
)

# =========================
# CORS (Vue → Flask)
# =========================
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": "*",
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    }
)

# =========================
# BLUEPRINTS
# =========================
app.register_blueprint(temperature_bp, url_prefix="/api")
app.register_blueprint(reports_bp, url_prefix="/api")

# =========================
# HEALTH CHECK
# =========================
@app.route("/health")
def health():
    return {"status": "ok"}

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
