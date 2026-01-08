import os
import time
import requests
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.datetime_utils import utc_to_chile

BASE_URL = "https://www.sinergygroupchile.cl/comGpsGate/api/v.1"

APPLICATION_ID = 234
GROUP_ID = 6746

_USERS_CACHE = {"data": None, "timestamp": 0}
_TEMPS_CACHE = {"data": None, "timestamp": 0}

_USERS_TTL = 300
_TEMPS_TTL = 20


class GpsGateService:

    def __init__(self):
        token = os.getenv("GPSGATE_TOKEN")
        if not token:
            raise RuntimeError("GPSGATE_TOKEN no configurado")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": token
        })

    # =========================
    # REQUEST BASE
    # =========================
    def _get(self, url: str):
        r = self.session.get(url, timeout=20)
        r.raise_for_status()
        return r.json()

    # =========================
    # ALIAS COMPATIBILIDAD
    # =========================
    def get_patentes(self):
        return self.get_users()

    # =========================
    # USUARIOS DEL GRUPO
    # =========================
    def get_users(self):
        now = time.time()

        if (
            _USERS_CACHE["data"] is not None
            and now - _USERS_CACHE["timestamp"] < _USERS_TTL
        ):
            return _USERS_CACHE["data"]

        groups = self._get(
            f"{BASE_URL}/applications/{APPLICATION_ID}/groups"
        )

        group = next(
            (g for g in groups if g.get("id") == GROUP_ID),
            None
        )

        if not group:
            raise RuntimeError(f"Grupo {GROUP_ID} no encontrado")

        users_ids = group.get("usersIds") or []
        if not users_ids:
            return []

        def fetch_user(user_id):
            try:
                user = self._get(
                    f"{BASE_URL}/applications/{APPLICATION_ID}/users/{user_id}"
                )

                nombre = (
                    user.get("surname")
                    or user.get("name")
                    or f"ID {user_id}"
                )

                return {
                    "user_id": user_id,
                    "surname": nombre
                }
            except Exception:
                return None

        users = []

        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(fetch_user, uid) for uid in users_ids]
            for f in as_completed(futures):
                r = f.result()
                if r:
                    users.append(r)

        _USERS_CACHE["data"] = users
        _USERS_CACHE["timestamp"] = now

        return users

    # =========================
    # TEMPERATURAS POR FECHA
    # =========================
    def get_temperaturas(self, user_id: int, date: str):
        tracks = self._get(
            f"{BASE_URL}/applications/{APPLICATION_ID}/users/{user_id}/tracks?Date={date}"
        )

        # ORDEN CORRECTO: UTC DESC
        tracks = sorted(
            tracks,
            key=lambda t: t.get("utc"),
            reverse=True
        )

        data = []

        for t in tracks:
            utc = t.get("utc")
            if not utc:
                continue

            vars = t.get("variables", {})

            data.append({
                "fecha_hora": utc_to_chile(utc),
                "temperatura_1": (
                    vars.get("dallasTemperature1")
                    or vars.get("temperatura1")
                ),
                "temperatura_2": (
                    vars.get("dallasTemperature2")
                    or vars.get("temperatura2")
                ),
            })

        return data

    # =========================
    # TEMPERATURAS RANGO
    # =========================
    def get_temperaturas_rango(self, user_id, from_date, to_date):
        inicio = datetime.fromisoformat(from_date)
        fin = datetime.fromisoformat(to_date)

        data = []
        fecha = inicio

        while fecha <= fin:
            date_str = fecha.strftime("%Y-%m-%d")
            tracks = self._get(
                f"{BASE_URL}/applications/{APPLICATION_ID}/users/{user_id}/tracks?Date={date_str}"
            )

            for t in tracks:
                utc = t.get("utc")
                if not utc:
                    continue

                vars = t.get("variables", {})

                data.append({
                    "_utc": utc,  # 👈 SOLO PARA ORDENAR
                    "fecha_hora": utc_to_chile(utc),
                    "temperatura_1": (
                        vars.get("dallasTemperature1")
                        or vars.get("temperatura1")
                    ),
                    "temperatura_2": (
                        vars.get("dallasTemperature2")
                        or vars.get("temperatura2")
                    ),
                })

            fecha += timedelta(days=1)

        # ✅ ORDEN REAL: MÁS NUEVO ARRIBA
        data.sort(
            key=lambda d: d["_utc"],
            reverse=True
        )

        # limpiar campo interno
        for d in data:
            d.pop("_utc", None)

        return data

    # =========================
    # TEMPERATURAS ACTUALES
    # =========================
    def get_temperaturas_actuales(self):
        now = time.time()

        if (
            _TEMPS_CACHE["data"] is not None
            and now - _TEMPS_CACHE["timestamp"] < _TEMPS_TTL
        ):
            return _TEMPS_CACHE["data"]

        users = self.get_users()
        resultados = []

        def fetch_last(user):
            try:
                tracks = self._get(
                    f"{BASE_URL}/applications/{APPLICATION_ID}/users/{user['user_id']}/tracks"
                )
                if not tracks:
                    return None

                last = tracks[-1]
                utc = last.get("utc")
                if not utc:
                    return None

                vars = last.get("variables", {})

                return {
                    "user_id": user["user_id"],
                    "surname": user["surname"],
                    "fecha_hora": utc_to_chile(utc),
                    "temperatura_1": (
                        vars.get("dallasTemperature1")
                        or vars.get("temperatura1")
                    ),
                    "temperatura_2": (
                        vars.get("dallasTemperature2")
                        or vars.get("temperatura2")
                    ),
                }

            except Exception:
                return None

        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(fetch_last, u) for u in users]
            for f in as_completed(futures):
                r = f.result()
                if r:
                    resultados.append(r)

        _TEMPS_CACHE["data"] = resultados
        _TEMPS_CACHE["timestamp"] = now

        return resultados
