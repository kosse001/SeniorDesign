"""Tests for Isolation Forest integration in Network Knight AlphaBuild 5."""
from datetime import datetime, timedelta, timezone
import tempfile
import unittest
from fastapi.testclient import TestClient
from backend.anomaly import SKLEARN_AVAILABLE
from backend.fleet import create_app
from backend.fleet_core import stamp

H = {"X-Network-Knight": "dashboard"}
PASSWORD = "isolated-anomaly-test-password"


@unittest.skipUnless(SKLEARN_AVAILABLE, "scikit-learn not installed")
class AnomalyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(self.tmp.name, worker=False)
        self.engine = self.app.state.engine
        self.tenant = self.engine.create_company("ML Lab", "admin", PASSWORD, True)
        self.did, self.key = self.engine.enroll(self.tenant, "Workstation-1", "Windows")
        self.client = TestClient(self.app)
        res = self.client.post("/api/login", headers=H, json={"username": "admin", "password": PASSWORD})
        self.assertEqual(res.status_code, 200)
        self.auth = {"Authorization": "Bearer " + self.key}

    def tearDown(self):
        self.client.close()
        self.engine.close()
        self.tmp.cleanup()

    def test_isolation_forest_trains_and_flags_outlier(self):
        start = datetime.now(timezone.utc) - timedelta(hours=2)
        normal_batch = [
            {
                "timestamp": stamp(start + timedelta(minutes=i * 2)),
                "source": "windows:Security",
                "host": "workstation-1",
                "ip": "10.0.0.10",
                "user": "alice" if i % 2 == 0 else "bob",
                "action": "windows_event",
                "severity": "info",
                "message": f"Routine service heartbeat check #{i}",
                "external_id": f"norm-{i}",
            }
            for i in range(60)
        ]
        res = self.client.post("/api/agent/events", json={"events": normal_batch}, headers=self.auth)
        self.assertEqual(res.status_code, 200, res.text)
        self.assertTrue(self.engine.anomaly_detector.is_ready(self.tenant))

        outlier = {
            "timestamp": stamp(),
            "source": "windows:Security",
            "host": "workstation-1",
            "ip": "203.0.113.99",
            "user": "admin_unknown",
            "action": "login_failed",
            "severity": "critical",
            "port": 4444,
            "message": "X" * 1500,
            "external_id": "outlier-1",
        }
        res2 = self.client.post("/api/agent/events", json={"events": [outlier]}, headers=self.auth)
        self.assertEqual(res2.status_code, 200, res2.text)

        alerts = self.client.get("/api/alerts").json()["alerts"]
        ml_alerts = [a for a in alerts if a["ruleId"] == "ML-001"]
        self.assertTrue(len(ml_alerts) >= 1)
        self.assertIsNotNone(ml_alerts[0]["score"])

        health = self.client.get("/api/health").json()
        self.assertTrue(health["ml_enabled"])
        self.assertTrue(health["ml_model_ready"])

        retrain = self.client.post("/api/ml/retrain", headers=H, json={})
        self.assertEqual(retrain.status_code, 200)
        self.assertTrue(retrain.json()["trained"])


if __name__ == "__main__":
    unittest.main()


class RuleAndTelemetryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(self.tmp.name, worker=False)
        self.engine = self.app.state.engine
        self.tenant = self.engine.create_company("Rule Lab", "admin", PASSWORD, True)
        self.did, self.key = self.engine.enroll(self.tenant, "Lab-PC", "Windows")
        self.client = TestClient(self.app)
        res = self.client.post("/api/login", headers=H, json={"username": "admin", "password": PASSWORD})
        self.assertEqual(res.status_code, 200)
        self.auth = {"Authorization": "Bearer " + self.key}

    def tearDown(self):
        self.client.close()
        self.engine.close()
        self.tmp.cleanup()

    def test_http_burst_risky_port_tls_and_malware_service_bursts(self):
        # TLS warning & exact HTTP URL telemetry
        r = self.client.post(
            "/api/agent/browser-telemetry",
            headers=self.auth,
            json={
                "events": [
                    {"kind": "tls_cert_warning", "url": "https://expired.badssl.com", "domain": "expired.badssl.com", "external_id": "tls-1"},
                    {"kind": "unprotected_http_site", "url": "http://neverssl.com", "domain": "neverssl.com", "ip": "93.184.216.34", "external_id": "http-1"},
                    {"kind": "unprotected_http_site", "url": "http://httpforever.com", "domain": "httpforever.com", "ip": "146.190.62.39", "external_id": "http-2"},
                    {"kind": "unprotected_http_site", "url": "http://neverssl.com/page", "domain": "neverssl.com", "ip": "93.184.216.34", "external_id": "http-3"},
                ]
            },
        )
        self.assertEqual(r.status_code, 200, r.text)

        # High-risk port + malware & service bursts
        now = stamp()
        burst = []
        for idx in range(3):
            burst.append({"timestamp": now, "source": "windows:Defender", "action": "malware_detected", "severity": "high", "message": "Test malware event", "external_id": f"mal-{idx}"})
            burst.append({"timestamp": now, "source": "windows:System", "action": "service_installed", "severity": "medium", "message": "Test service event", "external_id": f"svc-{idx}"})
        burst.append({"timestamp": now, "source": "agent:network", "action": "risky_port_connection", "severity": "high", "ip": "198.51.100.22", "port": 4444, "message": "Outbound port 4444", "external_id": "port-4444"})
        r2 = self.client.post("/api/agent/events", headers=self.auth, json={"events": burst})
        self.assertEqual(r2.status_code, 200, r2.text)

        rule_ids = {a["ruleId"] for a in self.client.get("/api/alerts").json()["alerts"]}
        for expected in ("TLS-001", "NET-001", "NET-002", "NET-003", "WIN-013", "WIN-014"):
            self.assertIn(expected, rule_ids, f"Missing alert {expected} in {rule_ids}")

        status_resp = self.client.get("/api/ml/status")
        self.assertEqual(status_resp.status_code, 200)
        self.assertIn("ml_enabled", status_resp.json())
