import time
import threading
import json
import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from app import app


def run_performance_benchmarks():
    print("=" * 70)
    print("⚡ MULTI-AGENT PERFORMANCE & CONCURRENCY BENCHMARK")
    print("=" * 70)

    client = app.test_client()
    latencies = []
    errors = 0

    # 1. Sequential API Latency Benchmark
    endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/api/agents", None),
        ("GET", "/api/doctors", None),
        ("GET", "/api/slots/1?date=2026-08-25", None),
        ("GET", "/api/analytics/metrics", None),
        ("POST", "/api/tools/execute", {"tool": "DOCTOR_SEARCH", "query": "Cardiology"}),
        ("POST", "/api/workflow/execute", {"query": "I have severe chest pain"})
    ]

    print("\n--- Phase 1: Sequential Endpoint Latency Benchmarks ---")
    for method, path, payload in endpoints:
        t0 = time.perf_counter()
        if method == "GET":
            res = client.get(path)
        else:
            res = client.post(path, json=payload)
        t1 = time.perf_counter()
        elapsed_ms = round((t1 - t0) * 1000, 2)
        latencies.append(elapsed_ms)
        status_sym = "✅" if res.status_code == 200 else "❌"
        print(f"{status_sym} [{method}] {path:<40} -> {res.status_code} ({elapsed_ms} ms)")

    # 2. Concurrency Load Test
    print("\n--- Phase 2: Concurrent Multi-Threaded Load Test ---")
    num_threads = 10
    results_lock = threading.Lock()
    concurrent_latencies = []
    thread_errors = []

    def worker(worker_id):
        worker_client = app.test_client()
        for _ in range(5):
            t_start = time.perf_counter()
            try:
                r = worker_client.get("/api/health")
                t_end = time.perf_counter()
                if r.status_code == 200:
                    with results_lock:
                        concurrent_latencies.append((t_end - t_start) * 1000)
                else:
                    with results_lock:
                        thread_errors.append(f"Worker {worker_id} got status {r.status_code}")
            except Exception as ex:
                with results_lock:
                    thread_errors.append(str(ex))

    threads = []
    t_load_start = time.perf_counter()
    for i in range(num_threads):
        t = threading.Thread(target=worker, args=(i,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    t_load_total = time.perf_counter() - t_load_start

    total_requests = len(concurrent_latencies)
    avg_latency = round(sum(concurrent_latencies) / total_requests, 2) if total_requests else 0
    p95_latency = round(sorted(concurrent_latencies)[int(total_requests * 0.95)], 2) if total_requests else 0
    throughput = round(total_requests / t_load_total, 2)

    print(f"• Total Concurrent Requests: {total_requests}")
    print(f"• Concurrent Errors        : {len(thread_errors)}")
    print(f"• Total Duration           : {round(t_load_total, 3)} seconds")
    print(f"• System Throughput        : {throughput} requests/sec")
    print(f"• Average Latency          : {avg_latency} ms")
    print(f"• 95th Percentile (p95)    : {p95_latency} ms")
    print("=" * 70)

    perf_report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_requests": total_requests,
        "throughput_rps": throughput,
        "avg_latency_ms": avg_latency,
        "p95_latency_ms": p95_latency,
        "errors": len(thread_errors)
    }

    with open("performance_benchmark_report.json", "w", encoding="utf-8") as f:
        json.dump(perf_report, f, indent=2)
    print("📁 Saved performance report to 'performance_benchmark_report.json'")

    return perf_report


if __name__ == "__main__":
    run_performance_benchmarks()
