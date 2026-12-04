# Network Knight · Beta AI Additions

This release builds on AlphaBuild 5 and integrates unsupervised anomaly detection alongside deterministic and browser/network rules.

## Implemented Capabilities

1. **Isolation Forest Anomaly Detection (`ML-001`):**
   - Per-company `TenantAnomalyManager` in `backend/anomaly.py` extracts 13 numeric features per live collector event and scales them via `StandardScaler`.
   - Trains automatically once 50 collector events are stored and retrains every 100 new events, saving per-tenant models under `backend/fleet-data/models/isolation-forest-<tenant>.joblib`.
   - Exposed via `GET /api/health`, `GET /api/ml/status`, and `POST /api/ml/retrain`, and surfaced in the **Administration** tab of the React UI with a **Retrain Isolation Forest** button.

2. **Browser Unencrypted HTTP (`NET-001`) & Exact URL / TLS Warning Capture (`TLS-001`):**
   - `NET-001` flags browser TCP port 80 connections observed in agent socket snapshots (`backend/fleet_inventory.py` and `backend/detection.py`).
   - `POST /api/agent/browser-telemetry` accepts authenticated telemetry from a lightweight browser extension or local proxy/DNS hook with exact `url`, `domain`, and `kind` (`unprotected_http_site` or `tls_cert_warning`), triggering `NET-001` or `TLS-001` with domain attribution.

3. **Additional Deterministic Rules (`backend/detection.py`):**
   - `NET-002`: 3 or more unencrypted HTTP (`port 80`) events from the same device within 5 minutes.
   - `NET-003`: Activity involving high-risk ports (`4444`, `1337`, `5900`, `23`, `6667`).
   - `WIN-013`: 3 or more `malware_detected` events on the same device within 5 minutes.
   - `WIN-014`: 3 or more `service_installed` events on the same device within 5 minutes.
