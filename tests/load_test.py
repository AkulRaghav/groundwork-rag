"""Load test script - simulates concurrent users hitting /chat.

Uses asyncio + httpx for concurrent requests (no locust dependency needed).
Simulates 20 concurrent users, reports failure rate and latency distribution.

Usage:
    python -m tests.load_test

Requires:
    - API server running on localhost:8000
    - Documents already ingested
"""

import asyncio
import statistics
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).parent.parent))

# Configuration
API_URL = "http://localhost:8000/api/v1/chat"
CONCURRENT_USERS = 20
QUESTIONS_PER_USER = 3
API_KEY = ""  # Set if auth is enabled

SAMPLE_QUESTIONS = [
    "What is the Pro plan pricing?",
    "How do I authenticate API requests?",
    "What payment methods are accepted?",
    "How do I set up Slack integration?",
    "What are the API rate limits?",
    "How do I cancel my subscription?",
    "What security certifications do you have?",
    "Is there a free trial?",
    "How does billing work?",
    "What webhook events are supported?",
    "How much storage does the free plan include?",
    "What happens to data after cancellation?",
    "How do I contact support?",
    "What is the uptime SLA?",
    "Can I get a refund?",
    "What is the capital of France?",
    "Tell me about machine learning",
    "What encryption is used?",
    "How do I troubleshoot login issues?",
    "What are the Enterprise plan features?",
]


async def simulate_user(user_id: int, results: list):
    """Simulate a single user sending multiple questions."""
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["X-API-Key"] = API_KEY

    async with httpx.AsyncClient(timeout=120) as client:
        for i in range(QUESTIONS_PER_USER):
            question = SAMPLE_QUESTIONS[
                (user_id * QUESTIONS_PER_USER + i) % len(SAMPLE_QUESTIONS)
            ]
            start = time.time()

            try:
                response = await client.post(
                    API_URL,
                    json={"message": question},
                    headers=headers,
                )
                latency = (time.time() - start) * 1000

                results.append(
                    {
                        "user_id": user_id,
                        "question": question,
                        "status_code": response.status_code,
                        "latency_ms": latency,
                        "success": response.status_code == 200,
                    }
                )

            except Exception as e:
                latency = (time.time() - start) * 1000
                results.append(
                    {
                        "user_id": user_id,
                        "question": question,
                        "status_code": 0,
                        "latency_ms": latency,
                        "success": False,
                        "error": str(e),
                    }
                )


async def run_load_test():
    """Run the load test with concurrent users."""
    print("=" * 70)
    print("GROUNDWORK LOAD TEST")
    print("=" * 70)
    print(f"\nConcurrent users: {CONCURRENT_USERS}")
    print(f"Questions per user: {QUESTIONS_PER_USER}")
    print(f"Total requests: {CONCURRENT_USERS * QUESTIONS_PER_USER}")
    print(f"Target: {API_URL}")
    print("-" * 70)

    results = []
    start_time = time.time()

    # Launch all users concurrently
    tasks = [simulate_user(i, results) for i in range(CONCURRENT_USERS)]
    await asyncio.gather(*tasks)

    total_time = time.time() - start_time

    # Analyze results
    total = len(results)
    successes = sum(1 for r in results if r["success"])
    failures = total - successes
    failure_rate = failures / total if total > 0 else 0

    latencies = [r["latency_ms"] for r in results if r["success"]]

    print(f"\n{'=' * 70}")
    print("RESULTS")
    print(f"{'=' * 70}")
    print(f"\nTotal requests:  {total}")
    print(f"Successes:       {successes}")
    print(f"Failures:        {failures}")
    print(f"Failure rate:    {failure_rate:.1%}")
    print(f"Total duration:  {total_time:.1f}s")
    print(f"Throughput:      {total / total_time:.1f} req/s")

    if latencies:
        print("\nLatency Distribution (successful requests):")
        print(f"  Min:    {min(latencies):.0f}ms")
        print(f"  Mean:   {statistics.mean(latencies):.0f}ms")
        print(f"  Median: {statistics.median(latencies):.0f}ms")
        print(f"  P95:    {sorted(latencies)[int(len(latencies) * 0.95)]:.0f}ms")
        print(f"  Max:    {max(latencies):.0f}ms")

    if failures > 0:
        print("\nFailed requests:")
        for r in results:
            if not r["success"]:
                error_msg = r.get("error", f"HTTP {r['status_code']}")
                print(f"  User {r['user_id']}: {error_msg} - {r['question'][:50]}")

    # Write results to file
    output_path = Path(__file__).parent.parent / "eval" / "load_test_results.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Load Test Results\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write("## Configuration\n")
        f.write(f"- Concurrent users: {CONCURRENT_USERS}\n")
        f.write(f"- Questions per user: {QUESTIONS_PER_USER}\n")
        f.write(f"- Total requests: {total}\n\n")
        f.write("## Results\n\n")
        f.write("| Metric | Value |\n|--------|-------|\n")
        f.write(f"| Total Requests | {total} |\n")
        f.write(f"| Successes | {successes} |\n")
        f.write(f"| Failures | {failures} |\n")
        f.write(f"| Failure Rate | {failure_rate:.1%} |\n")
        f.write(f"| Total Duration | {total_time:.1f}s |\n")
        f.write(f"| Throughput | {total / total_time:.1f} req/s |\n")
        if latencies:
            f.write(f"| Min Latency | {min(latencies):.0f}ms |\n")
            f.write(f"| Mean Latency | {statistics.mean(latencies):.0f}ms |\n")
            f.write(f"| Median Latency | {statistics.median(latencies):.0f}ms |\n")
            f.write(
                f"| P95 Latency | {sorted(latencies)[int(len(latencies) * 0.95)]:.0f}ms |\n"
            )
            f.write(f"| Max Latency | {max(latencies):.0f}ms |\n")

    print("\n✅ Results written to eval/load_test_results.md")


if __name__ == "__main__":
    asyncio.run(run_load_test())
