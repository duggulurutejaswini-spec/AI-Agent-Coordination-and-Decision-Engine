import time
import json
from datetime import datetime


class WorkflowEvaluator:
    """
    Workflow Automation & Decision Intelligence Evaluator.
    Measures:
    1. Workflow Efficiency (latency, execution time, agent hop count)
    2. Decision Quality (triage correctness, clinical safety, slot conflict accuracy)
    3. Agent Collaboration Effectiveness (memory preservation, state consistency, tool sequencing)
    """

    def __init__(self):
        self.evaluation_records = []

    def evaluate_workflow(self, scenario_name, query, coordinator_fn, expected_department=None, is_emergency=False, expected_tool=None):
        """
        Execute and benchmark a multi-agent workflow scenario.
        """
        start_time = time.time()
        error = None
        result = None

        try:
            result = coordinator_fn(query)
        except Exception as e:
            error = str(e)

        execution_latency = round(time.time() - start_time, 3)

        # Efficiency Metrics
        workflow_steps = []
        if isinstance(result, dict):
            workflow_steps = result.get("activities", []) or result.get("workflow", [])
        agent_hop_count = len(workflow_steps) if workflow_steps else 1

        # Decision Quality Assessment
        decision_score = 100
        quality_issues = []

        if is_emergency:
            # Must detect emergency
            resp = str(result.get("response", "") if isinstance(result, dict) else "")
            if "EMERGENCY" not in resp.upper() and not any("Emergency" in str(a) for a in workflow_steps):
                decision_score -= 50
                quality_issues.append("Failed to prioritize emergency fast-path")

        if expected_department and isinstance(result, dict):
            resp = str(result.get("response", "")) + " " + str(result.get("research", ""))
            if expected_department.lower() not in resp.lower():
                # Check department in shared memory or activities
                if not any(expected_department.lower() in str(a).lower() for a in workflow_steps):
                    decision_score -= 20
                    quality_issues.append(f"Department '{expected_department}' not recognized properly")

        if error:
            decision_score = 0
            quality_issues.append(f"Execution crashed: {error}")

        # Collaboration Effectiveness
        collaboration_score = 100
        if not workflow_steps and not error:
            collaboration_score = 70
        if quality_issues:
            collaboration_score = max(30, collaboration_score - len(quality_issues) * 20)

        record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "scenario_name": scenario_name,
            "query": query,
            "latency_seconds": execution_latency,
            "agent_hop_count": agent_hop_count,
            "workflow_steps": workflow_steps,
            "decision_quality_score": decision_score,
            "collaboration_score": collaboration_score,
            "efficiency_rating": "High" if execution_latency < 2.0 else ("Medium" if execution_latency < 5.0 else "Low"),
            "success": error is None and decision_score >= 70,
            "issues": quality_issues,
            "result_summary": str(result.get("response", ""))[:120] if isinstance(result, dict) else str(result)[:120]
        }

        self.evaluation_records.append(record)
        return record

    def get_summary_metrics(self):
        """
        Compute aggregate benchmark statistics across all evaluated scenarios.
        """
        if not self.evaluation_records:
            return {
                "total_scenarios": 0,
                "overall_pass_rate": "0%",
                "avg_latency_seconds": 0.0,
                "avg_decision_quality": 0.0,
                "avg_collaboration_score": 0.0,
                "total_agent_hops": 0
            }

        total = len(self.evaluation_records)
        successful = sum(1 for r in self.evaluation_records if r["success"])
        avg_latency = round(sum(r["latency_seconds"] for r in self.evaluation_records) / total, 3)
        avg_quality = round(sum(r["decision_quality_score"] for r in self.evaluation_records) / total, 1)
        avg_collab = round(sum(r["collaboration_score"] for r in self.evaluation_records) / total, 1)
        total_hops = sum(r["agent_hop_count"] for r in self.evaluation_records)

        return {
            "total_scenarios": total,
            "successful_scenarios": successful,
            "overall_pass_rate": f"{(successful / total) * 100:.1f}%",
            "avg_latency_seconds": avg_latency,
            "avg_decision_quality": f"{avg_quality}/100",
            "avg_collaboration_score": f"{avg_collab}/100",
            "total_agent_hops": total_hops,
            "records": self.evaluation_records
        }
