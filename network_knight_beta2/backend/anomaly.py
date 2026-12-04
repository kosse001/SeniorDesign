"""Unsupervised Isolation Forest anomaly detection for Network Knight AlphaBuild 5."""
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3

try:
    import joblib
    import numpy as np
    from sklearn.ensemble import IsolationForest
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    joblib = None
    np = None
    IsolationForest = None
    StandardScaler = None
    SKLEARN_AVAILABLE = False

SEVERITY_MAP = {"info": 0.0, "low": 1.0, "medium": 2.0, "high": 3.0, "critical": 4.0}
FEATURE_NAMES = [
    "severity_num",
    "port_num",
    "has_port",
    "known_ip",
    "known_user",
    "is_login_failed",
    "is_login_success",
    "hour_of_day",
    "events_60s_device",
    "events_300s_ip",
    "failed_60s_ip",
    "distinct_users_300s_ip",
    "message_len",
]


def _known(value) -> bool:
    return str(value).strip().lower() not in ("", "-", "unknown", "none", "null")


def extract_features(db: sqlite3.Connection, event: dict) -> list[float]:
    """Build a fixed-length numeric feature vector for a tenant-scoped collector event."""
    ts_str = event["ts"]
    dt = datetime.fromisoformat(ts_str)
    start_60s = (dt - timedelta(seconds=60)).isoformat(timespec="milliseconds")
    start_300s = (dt - timedelta(seconds=300)).isoformat(timespec="milliseconds")
    tenant = event.get("tenant", "")
    device = event.get("device", event.get("dataset", ""))
    ip = event.get("ip", "unknown")
    action = event.get("action", "")
    event_id = event.get("id")

    id_clause = " AND id<=?" if event_id is not None else ""
    id_arg = (int(event_id),) if event_id is not None else ()

    events_60s_device = db.execute(
        f"SELECT COUNT(*) FROM events WHERE tenant=? AND device=? AND origin='collector' AND ts BETWEEN ? AND ?{id_clause}",
        (tenant, device, start_60s, ts_str, *id_arg),
    ).fetchone()[0]

    if _known(ip):
        events_300s_ip = db.execute(
            f"SELECT COUNT(*) FROM events WHERE tenant=? AND ip=? AND origin='collector' AND ts BETWEEN ? AND ?{id_clause}",
            (tenant, ip, start_300s, ts_str, *id_arg),
        ).fetchone()[0]
        failed_60s_ip = db.execute(
            f"SELECT COUNT(*) FROM events WHERE tenant=? AND ip=? AND action='login_failed' AND origin='collector' AND ts BETWEEN ? AND ?{id_clause}",
            (tenant, ip, start_60s, ts_str, *id_arg),
        ).fetchone()[0]
        distinct_users_300s_ip = db.execute(
            f"SELECT COUNT(DISTINCT lower(user)) FROM events WHERE tenant=? AND ip=? AND origin='collector' AND ts BETWEEN ? AND ?{id_clause}",
            (tenant, ip, start_300s, ts_str, *id_arg),
        ).fetchone()[0]
    else:
        events_300s_ip = 1
        failed_60s_ip = 1 if action == "login_failed" else 0
        distinct_users_300s_ip = 1 if _known(event.get("user")) else 0

    raw_port = event.get("port")
    has_port = 1.0 if raw_port not in (None, "") else 0.0
    port_num = float(raw_port) if has_port else 0.0

    return [
        SEVERITY_MAP.get(str(event.get("severity", "low")), 1.0),
        port_num,
        has_port,
        1.0 if _known(ip) else 0.0,
        1.0 if _known(event.get("user")) else 0.0,
        1.0 if action == "login_failed" else 0.0,
        1.0 if action == "login_success" else 0.0,
        float(dt.hour),
        float(events_60s_device),
        float(events_300s_ip),
        float(failed_60s_ip),
        float(distinct_users_300s_ip),
        float(len(str(event.get("message", "")))),
    ]


class TenantAnomalyManager:
    """Manages isolated per-company IsolationForest models, persistence, and scoring."""

    def __init__(
        self,
        models_dir: str | Path | None = None,
        min_train_samples: int = 50,
        retrain_interval: int = 100,
        contamination: float | str = 0.05,
        random_state: int = 42,
    ) -> None:
        self.models_dir = Path(models_dir) if models_dir else None
        self.min_train_samples = min_train_samples
        self.retrain_interval = retrain_interval
        self.contamination = contamination
        self.random_state = random_state
        self._state: dict[str, dict] = {}

    def _model_path(self, tenant: str) -> Path | None:
        if not self.models_dir:
            return None
        safe = "".join(c for c in tenant if c.isalnum() or c in ("-", "_")) or "default"
        return self.models_dir / f"isolation-forest-{safe}.joblib"

    def _entry(self, tenant: str) -> dict:
        entry = self._state.get(tenant)
        if entry is None:
            entry = {"scaler": None, "model": None, "samples_since_fit": 0}
            path = self._model_path(tenant)
            if path and path.exists() and SKLEARN_AVAILABLE:
                try:
                    payload = joblib.load(path)
                    if payload.get("features") == FEATURE_NAMES:
                        entry["scaler"] = payload["scaler"]
                        entry["model"] = payload["model"]
                except Exception:
                    pass
            self._state[tenant] = entry
        return entry

    def _save(self, tenant: str, entry: dict) -> None:
        path = self._model_path(tenant)
        if not path or entry["model"] is None or entry["scaler"] is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        joblib.dump({"features": FEATURE_NAMES, "scaler": entry["scaler"], "model": entry["model"]}, tmp)
        tmp.replace(path)

    def is_ready(self, tenant: str | None = None) -> bool:
        if tenant is not None:
            return self._entry(tenant)["model"] is not None
        return any(v["model"] is not None for v in self._state.values())

    def fit_from_db(self, db: sqlite3.Connection, tenant: str, limit: int = 5000) -> bool:
        if not SKLEARN_AVAILABLE:
            return False
        rows = db.execute(
            "SELECT * FROM events WHERE tenant=? AND origin='collector' ORDER BY id DESC LIMIT ?",
            (tenant, limit),
        ).fetchall()
        if len(rows) < self.min_train_samples:
            return False
        matrix = np.array([extract_features(db, dict(r)) for r in reversed(rows)], dtype=float)
        scaler = StandardScaler()
        scaled = scaler.fit_transform(matrix)
        model = IsolationForest(
            n_estimators=100,
            contamination=self.contamination,
            random_state=self.random_state,
            n_jobs=-1,
        )
        model.fit(scaled)
        entry = self._entry(tenant)
        entry["scaler"] = scaler
        entry["model"] = model
        entry["samples_since_fit"] = 0
        self._save(tenant, entry)
        return True

    def score_event(self, db: sqlite3.Connection, event: dict) -> dict | None:
        if not SKLEARN_AVAILABLE:
            return None
        tenant = event.get("tenant", "")
        entry = self._entry(tenant)
        entry["samples_since_fit"] += 1
        if entry["model"] is None or entry["samples_since_fit"] >= self.retrain_interval:
            self.fit_from_db(db, tenant)
        if entry["model"] is None or entry["scaler"] is None:
            return None
        vec = np.array([extract_features(db, event)], dtype=float)
        scaled = entry["scaler"].transform(vec)
        pred = int(entry["model"].predict(scaled)[0])
        score = float(entry["model"].decision_function(scaled)[0])
        return {
            "is_anomaly": pred == -1,
            "score": round(score, 4),
            "features": dict(zip(FEATURE_NAMES, vec[0].tolist())),
        }
