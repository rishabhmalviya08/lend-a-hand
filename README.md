# LendAHand

```bash
curl -X POST http://localhost:8000/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Kitchen Sink Repair",
    "description": "Leaky faucet in kitchen, dripping for 2 days",
    "category": "plumbing",
    "location": "San Jose, CA",
    "urgency": "normal",
    "estimated_pay": "$30-50",
    "caller_name": "Margaret",
    "contact_info": "Call back via LendAHand"
  }'
```
