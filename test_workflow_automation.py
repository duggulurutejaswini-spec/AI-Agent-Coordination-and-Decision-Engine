import unittest
from agents.coordinator_agent import CoordinatorAgent
from agents.analysis_agent import AnalysisAgent
from utils.workflow_evaluator import WorkflowEvaluator


class TestWorkflowAutomation(unittest.TestCase):

    def setUp(self):
        self.coordinator = CoordinatorAgent()
        self.analysis_agent = AnalysisAgent()
        self.evaluator = WorkflowEvaluator()

    def test_emergency_fast_path(self):
        """Emergency workflows should immediately bypass routine booking."""
        query = "I have severe chest pain and cannot breathe"
        result = self.coordinator.process_query(query)
        self.assertIn("EMERGENCY", result["response"].upper())

    def test_analysis_agent_severity(self):
        """Analysis agent correctly identifies symptom urgency."""
        res_critical = self.analysis_agent.analyze_severity_and_priority("severe chest pain and stroke symptoms")
        self.assertEqual(res_critical["severity_level"], "Critical")
        self.assertEqual(res_critical["urgency_score"], 10)

        res_routine = self.analysis_agent.analyze_severity_and_priority("routine skin checkup")
        self.assertEqual(res_routine["severity_level"], "Low")

    def test_analysis_doctor_comparison(self):
        """Analysis agent can compare multiple doctor profiles."""
        sample_doctors = [
            {"name": "Dr. Ravi", "department": "Cardiology", "available_time": "10:00 AM"},
            {"name": "Dr. Priya", "department": "Dermatology", "available_time": "2:00 PM"}
        ]
        comparison = self.analysis_agent.compare_doctor_options("morning appointment", sample_doctors)
        self.assertIsNotNone(comparison["recommended_doctor"])
        self.assertEqual(comparison["recommended_doctor"]["name"], "Dr. Ravi")

    def test_workflow_evaluator_metrics(self):
        """Evaluator records latency, quality score, and hops accurately."""
        rec = self.evaluator.evaluate_workflow(
            scenario_name="Test Emergency",
            query="Heart attack emergency",
            coordinator_fn=self.coordinator.process_query,
            is_emergency=True
        )
        self.assertTrue(rec["success"])
        self.assertGreater(rec["decision_quality_score"], 70)
        self.assertGreater(rec["latency_seconds"], 0.0)

        summary = self.evaluator.get_summary_metrics()
        self.assertEqual(summary["total_scenarios"], 1)
        self.assertEqual(summary["successful_scenarios"], 1)

    def test_dynamic_multi_tool_chaining(self):
        """Multi-tool orchestration can chain tools properly."""
        tools = self.coordinator.select_multiple_tools("Find a cardiologist and book appointment")
        self.assertIn("DOCTOR_SEARCH", tools)
        self.assertIn("APPOINTMENT_BOOKING", tools)


if __name__ == "__main__":
    unittest.main()
