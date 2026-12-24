# TicketPilot

CLI script that triages support tickets from `tickets.json` using an OpenAI-compatible tool-calling model. For each ticket it calls lookup/classification/refund tools in a loop, picks a category (`billing`, `shipping`, `bug`, or `other`), and drafts a short reply.

## Layout

- `main.py` - entry point
- `agent.py` - prompt, reply parser, and tool-calling loop
- `tools.py` - mock orders, tool functions, and JSON schemas
- `config.py` - `.env` loading and validation
- `tickets.json` - sample tickets
- `live_test.py` - quick smoke test against a live model
- `tests/test_offline.py` - offline unit tests with a fake client

## Setup

From the `TicketPilot` directory (Windows PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Set `LLM_API_KEY`, `LLM_MODEL`, and `LLM_BASE_URL`.

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
```
## Tools

- `lookup_order(order_id)` - order status, delivery status, and amount from mock data
- `classify_ticket_category(text)` - keyword classification (`billing`, `shipping`, `bug`, `other`)
- `check_refund_eligibility(order_id)` - checks refund rules without issuing a refund
- `escalate_to_human(reason)` - simulated handoff for unclear or risky tickets

Refund rules: duplicate charges and lost parcels qualify; delivered orders qualify within 30 days; undelivered, failed-payment, and older orders don't.

The agent uses a multi-round tool-calling loop and stops after `MAX_TOOL_ROUNDS` (default `5`) to prevent infinite loops.

## Internship

This project was built during the remote [AI Engineer Internship](https://www.skill-me-intern.in/internships/ai-engineer) at [SkillMe](https://www.skill-me-intern.in/). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe AI Engineer Internship](https://img.shields.io/static/v1?label=SkillMe&message=AI%20Engineer%20Internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3741)

**Verified Proof of Work:**

https://www.skill-me-intern.in/portfolio.html?student_id=3741

