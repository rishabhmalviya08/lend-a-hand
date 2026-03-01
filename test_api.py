"""
LendAHand API test cases.
Run the server first: python main.py
Then run: python test_api.py
"""

import httpx

BASE_URL = "http://localhost:8000"

test_cases = [
    {
        "name": "Plumbing — Kitchen Sink Repair",
        "payload": {
            "name": "Margaret",
            "phone": "Call back via LendAHand",
            "location": "San Jose, CA",
            "task_description": "Leaky faucet in kitchen sink, dripping for 2 days",
            "urgency": "normal",
            "estimated_pay": "$30-50",
        },
    },
    {
        "name": "Moving — Furniture to Storage",
        "payload": {
            "name": "James",
            "phone": "Call back via LendAHand",
            "location": "Sunnyvale, CA",
            "task_description": "Need help moving a couch and bookshelf to a storage unit 10 minutes away",
            "urgency": "low",
        },
    },
    {
        "name": "Urgent Grocery Run",
        "payload": {
            "name": "Harold",
            "phone": "Call back via LendAHand",
            "location": "Mountain View, CA",
            "task_description": "Need someone to pick up prescriptions and grocery shopping from Safeway. List provided.",
            "urgency": "urgent",
            "estimated_pay": "$20 + gas",
        },
    },
    {
        "name": "General Help — Benefits Inquiry",
        "payload": {
            "name": "Robert",
            "phone": "Call back via LendAHand",
            "location": "Palo Alto, CA",
            "task_description": "Vietnam veteran needs help understanding and filling out VA benefits application forms",
            "urgency": "normal",
        },
    },
    {
        "name": "Yard Work — Lawn and Hedges",
        "payload": {
            "name": "Dorothy",
            "phone": "Call back via LendAHand",
            "location": "Santa Clara, CA",
            "task_description": "Front and back yard need mowing, hedges along driveway need trimming",
            "urgency": "low",
            "estimated_pay": "$40-60",
        },
    },
    {
        "name": "Companionship — Weekly Visit",
        "payload": {
            "name": "Eleanor",
            "phone": "Call back via LendAHand",
            "location": "Campbell, CA",
            "task_description": "Looking for someone to visit once a week for conversation, cards, or a short walk",
            "urgency": "low",
        },
    },
]


def run_tests():
    passed = 0
    failed = 0

    # Root endpoint
    print("\n--- Root Endpoint ---")
    try:
        resp = httpx.get(f"{BASE_URL}/", timeout=5)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.json()}")
        assert resp.status_code == 200
        passed += 1
        print("PASSED")
    except Exception as e:
        print(f"FAILED: {e}")
        failed += 1

    for i, test in enumerate(test_cases, 1):
        print(f"\n--- Test {i}: {test['name']} ---")
        try:
            resp = httpx.post(f"{BASE_URL}/jobs", json=test["payload"], timeout=15)
            print(f"Status: {resp.status_code}")
            print(f"Response: {resp.json()}")
            assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
            passed += 1
            print("PASSED")
        except Exception as e:
            print(f"FAILED: {e}")
            failed += 1

    # Health check
    print("\n--- Health Check ---")
    try:
        resp = httpx.get(f"{BASE_URL}/health", timeout=5)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.json()}")
        assert resp.status_code == 200
        passed += 1
        print("PASSED")
    except Exception as e:
        print(f"FAILED: {e}")
        failed += 1

    print(f"\n{'='*40}")
    print(f"Results: {passed} passed, {failed} failed out of {passed + failed} tests")


if __name__ == "__main__":
    run_tests()
