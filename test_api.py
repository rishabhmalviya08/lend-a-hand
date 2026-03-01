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
            "title": "Kitchen Sink Repair",
            "description": "Leaky faucet in kitchen, dripping for 2 days",
            "category": "plumbing",
            "location": "San Jose, CA",
            "urgency": "normal",
            "estimated_pay": "$30-50",
            "caller_name": "Margaret",
            "contact_info": "Call back via LendAHand",
        },
    },
    {
        "name": "Moving — Furniture to Storage",
        "payload": {
            "title": "Move Furniture to Storage",
            "description": "Need help moving a couch and bookshelf to a storage unit 10 minutes away",
            "category": "moving",
            "location": "Sunnyvale, CA",
            "urgency": "low",
        },
    },
    {
        "name": "Urgent Grocery Run",
        "payload": {
            "title": "Urgent Grocery Pickup",
            "description": "Need someone to pick up prescriptions and groceries from Safeway. List provided.",
            "category": "grocery",
            "location": "Mountain View, CA",
            "urgency": "urgent",
            "estimated_pay": "$20 + gas",
            "caller_name": "Harold",
            "contact_info": "Call back via LendAHand",
        },
    },
    {
        "name": "General Help — Benefits Inquiry",
        "payload": {
            "title": "Help with VA Benefits Paperwork",
            "description": "Vietnam veteran needs help understanding and filling out VA benefits application forms",
            "category": "general_help",
            "location": "Palo Alto, CA",
            "urgency": "normal",
            "caller_name": "Robert",
        },
    },
    {
        "name": "Yard Work — Lawn and Hedges",
        "payload": {
            "title": "Lawn Mowing and Hedge Trimming",
            "description": "Front and back yard need mowing, hedges along driveway need trimming",
            "category": "yard_work",
            "location": "Santa Clara, CA",
            "urgency": "low",
            "estimated_pay": "$40-60",
            "caller_name": "Dorothy",
            "contact_info": "Call back via LendAHand",
        },
    },
    {
        "name": "Companionship — Weekly Visit",
        "payload": {
            "title": "Weekly Companionship Visit",
            "description": "Looking for someone to visit once a week for conversation, cards, or a short walk",
            "category": "companionship",
            "location": "Campbell, CA",
            "urgency": "low",
            "caller_name": "Eleanor",
        },
    },
]


def run_tests():
    passed = 0
    failed = 0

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
