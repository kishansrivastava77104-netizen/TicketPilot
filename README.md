# TicketPilot

CLI script that triages support tickets from `tickets.json` using an OpenAI-compatible tool-calling model. For each ticket it calls lookup/classification/refund tools in a loop, picks a category (`billing`, `shipping`, `bug`, or `other`), and drafts a short reply.

## Layout

* `main.py` - entry point (runs all tickets or a single ticket ID)
* `agent.py` - prompt, reply parser, and tool-calling loop
* `tools.py` - mock orders, tool functions, and JSON schemas
* `config.py` - `.env` loading and validation
* `tickets.json` - sample tickets
* `live\_test.py` - quick smoke test against a live model
* `tests/test\_offline.py` - offline unit tests with a fake client

## Setup

From the `TicketPilot` directory (Windows PowerShell):

```powershell
py -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Set `LLM\_API\_KEY`, `LLM\_MODEL`, and `LLM\_BASE\_URL` (leave `LLM\_BASE\_URL` empty if using OpenAI directly). A `.env` placed one folder above `TicketPilot` is also picked up.

## Run

```powershell
# all tickets
.\\.venv\\Scripts\\python.exe main.py

# one ticket
.\\.venv\\Scripts\\python.exe main.py TKT-003
```

## Tests

```powershell
# offline (no API key needed)
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -t . -v

# live (hits your configured API)
.\\.venv\\Scripts\\python.exe live\_test.py
```

## Tools

* `lookup\_order(order\_id)` - order status, delivery status, and amount from mock data
* `classify\_ticket\_category(text)` - keyword hint (`billing`, `shipping`, `bug`, `other`)
* `check\_refund\_eligibility(order\_id)` - checks refund rules (doesn't issue a refund)
* `escalate\_to\_human(reason)` - simulated handoff for unclear or risky tickets

Refund rules: duplicate charges and lost parcels qualify; delivered orders qualify within 30 days; undelivered, failed-payment, and older orders don't. The loop ## Internship

This project was built during the remote [AI engineer internship](https://www.skill-me-intern.in/internships/ai-engineer?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe AI engineer internship](https://img.shields.io/static/v1?label=SkillMe&message=AI%20engineer%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3741)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=3741stops after `MAX\_TOOL\_ROUNDS` (default `5`) and falls back to a generic reply.

