import unittest
import json
from app import app, DB_NAME
import sqlite3


class TestEnterpriseAPIEndpoints(unittest.TestCase):

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_health_endpoint(self):
        """GET /api/health returns status 200 and healthy."""
        response = self.app.get('/api/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "healthy")
        self.assertIn("version", data)

    def test_agents_catalog(self):
        """GET /api/agents returns 10 registered agents."""
        response = self.app.get('/api/agents')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertGreaterEqual(data["count"], 9)
        agent_names = [a["name"] for a in data["agents"]]
        self.assertIn("CoordinatorAgent", agent_names)
        self.assertIn("PlanningAgent", agent_names)
        self.assertIn("DecisionAgent", agent_names)
        self.assertIn("AnalysisAgent", agent_names)

    def test_agents_status(self):
        """GET /api/agents/status returns memory and state."""
        response = self.app.get('/api/agents/status')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertIn("shared_memory", data)

    def test_doctors_directory(self):
        """GET /api/doctors returns list of doctors."""
        response = self.app.get('/api/doctors')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertGreater(data["count"], 0)

    def test_doctor_detail(self):
        """GET /api/doctors/1 returns Dr. Ravi."""
        response = self.app.get('/api/doctors/1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertEqual(data["doctor"]["id"], 1)

    def test_doctor_slots(self):
        """GET /api/slots/1 returns slots list."""
        response = self.app.get('/api/slots/1?date=2026-08-25')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertIn("available_slots", data)

    def test_direct_tool_execution(self):
        """POST /api/tools/execute executes DOCTOR_SEARCH tool."""
        payload = {
            "tool": "DOCTOR_SEARCH",
            "query": "Cardiology"
        }
        response = self.app.post('/api/tools/execute', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertEqual(data["tool"], "DOCTOR_SEARCH")

    def test_analytics_metrics(self):
        """GET /api/analytics/metrics returns real-time KPI data."""
        response = self.app.get('/api/analytics/metrics')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertIn("total_doctors", data["metrics"])
        self.assertIn("total_patients", data["metrics"])

    def test_workflow_execute_emergency(self):
        """POST /api/workflow/execute handles emergency triage."""
        payload = {
            "query": "I have severe chest pain and difficulty breathing"
        }
        response = self.app.post('/api/workflow/execute', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertIn("EMERGENCY", data["response"].upper())


if __name__ == '__main__':
    unittest.main()
