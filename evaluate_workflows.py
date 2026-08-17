import sys
import os
import json
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from agents.coordinator_agent import CoordinatorAgent
from utils.workflow_evaluator import WorkflowEvaluator


def run_comprehensive_evaluation():
    print("=" * 70)
    print("🚀 RUNNING COMPREHENSIVE WORKFLOW AUTOMATION & DECISION BENCHMARK")
    print("=" * 70)

    coordinator = CoordinatorAgent()
    evaluator = WorkflowEvaluator()

    scenarios = [
        {
            "name": "Emergency Acute Triage",
            "query": "I have severe chest pain and difficulty breathing",
            "is_emergency": True,
            "expected_dept": "Cardiology"
        },
        {
            "name": "Dermatology Specialist Match & Research",
            "query": "I have skin rash and acne on my face",
            "is_emergency": False,
            "expected_dept": "Dermatology"
        },
        {
            "name": "Neurology Consultation Recommendation",
            "query": "Severe migraine and dizziness since morning",
            "is_emergency": False,
            "expected_dept": "Neurology"
        },
        {
            "name": "Direct Doctor Specialty Search",
            "query": "I need to consult a cardiologist",
            "is_emergency": False,
            "expected_dept": "Cardiology"
        },
        {
            "name": "Single-Step Appointment Booking",
            "query": "Book an appointment for Rajesh Kumar phone 9876543210 with Dr. Ravi tomorrow at 10:00 AM",
            "is_emergency": False,
            "expected_dept": "Cardiology"
        },
        {
            "name": "Slot Availability Verification",
            "query": "Is Dr. Priya available on August 20 at 2:00 PM?",
            "is_emergency": False,
            "expected_dept": "Dermatology"
        },
        {
            "name": "General Healthcare Query",
            "query": "Hello, how can your AI hospital system assist me today?",
            "is_emergency": False,
            "expected_dept": None
        }
    ]

    for idx, sc in enumerate(scenarios, 1):
        print(f"\n[{idx}/{len(scenarios)}] Evaluating: {sc['name']}")
        print(f"Query: \"{sc['query']}\"")
        rec = evaluator.evaluate_workflow(
            scenario_name=sc["name"],
            query=sc["query"],
            coordinator_fn=coordinator.process_query,
            expected_department=sc.get("expected_dept"),
            is_emergency=sc.get("is_emergency", False)
        )
        status_icon = "✅" if rec["success"] else "⚠️"
        print(f"{status_icon} Result: Latency={rec['latency_seconds']}s | Hops={rec['agent_hop_count']} | Quality={rec['decision_quality_score']}/100 | Collab={rec['collaboration_score']}/100")

    summary = evaluator.get_summary_metrics()

    print("\n" + "=" * 70)
    print("📊 WORKFLOW EVALUATION BENCHMARK SUMMARY")
    print("=" * 70)
    print(f"• Total Scenarios Evaluated  : {summary['total_scenarios']}")
    print(f"• Successful Workflows       : {summary['successful_scenarios']}")
    print(f"• Overall Success Rate       : {summary['overall_pass_rate']}")
    print(f"• Average Execution Latency  : {summary['avg_latency_seconds']} seconds")
    print(f"• Average Decision Quality   : {summary['avg_decision_quality']}")
    print(f"• Collaboration Score        : {summary['avg_collaboration_score']}")
    print(f"• Total Agent Steps Executed : {summary['total_agent_hops']}")
    print("=" * 70)

    # Save summary report to JSON
    with open("workflow_evaluation_report.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("📁 Saved evaluation report to 'workflow_evaluation_report.json'")

    return summary


if __name__ == "__main__":
    run_comprehensive_evaluation()
