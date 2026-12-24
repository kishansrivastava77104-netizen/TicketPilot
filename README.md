# TicketPilot 🎫

**AI-Powered Support Ticket Triage Agent**

TicketPilot is a Python-based CLI application that uses an OpenAI-compatible tool-calling LLM to automatically analyze and triage customer support tickets.

It reads support tickets from `tickets.json`, classifies them into categories, calls relevant tools to gather order and refund information, and generates helpful customer support replies.

## 🚀 Features

- Automated support ticket analysis
- AI-powered tool calling
- Automatic ticket classification
- Order status lookup
- Refund eligibility checking
- Multi-round tool-calling loop
- Human escalation for unclear or risky tickets
- Safety limit to prevent infinite tool-calling loops
- Batch processing of multiple support tickets
- Offline unit testing with a fake client

## 📁 Project Structure

```text
TicketPilot/
│
├── main.py
├── agent.py
├── tools.py
├── config.py
├── tickets.json
├── live_test.py
├── requirements.txt
├── .env.example
│
└── tests/
    └── test_offline.py
```

## 🛠️ Technologies Used

- Python
- Large Language Models (LLMs)
- OpenAI-Compatible API
- Function / Tool Calling
- JSON
- Environment Variables
- Unit Testing

## ⚙️ Setup and Installation

Clone the repository:

```bash
git clone https://github.com/kishansrivastava77104-netizen/TicketPilot.git
```

Navigate to the project directory:

```bash
cd TicketPilot
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create your environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure:

```env
LLM_API_KEY=your_api_key_here
LLM_MODEL=your_model_name
LLM_BASE_URL=
```

Use your own API credentials. Never upload your actual `.env` file or API key to GitHub.

## ▶️ Run the Project

Run all sample tickets:

```powershell
.\.venv\Scripts\python.exe main.py
```

Run a specific ticket:

```powershell
.\.venv\Scripts\python.exe main.py TKT-003
```

## 🔧 Available Tools

| Tool | Description |
|---|---|
| `lookup_order(order_id)` | Retrieves order status, delivery status, and amount from mock data. |
| `classify_ticket_category(text)` | Classifies tickets as billing, shipping, bug, or other. |
| `check_refund_eligibility(order_id)` | Checks whether an order qualifies for a refund. |
| `escalate_to_human(reason)` | Simulates escalation for unclear or risky tickets. |

**Refund Rules:**
- Duplicate charges and lost parcels qualify.
- Delivered orders qualify within 30 days.
- Undelivered, failed-payment, and older orders do not qualify.

## 🔄 Multi-Round Tool-Calling Workflow

TicketPilot uses a multi-round tool-calling loop:

1. Reads a customer support ticket.
2. Determines which tools are needed.
3. Executes the requested tools.
4. Sends tool results back to the model.
5. Generates a final category and customer reply.

A configurable safety limit (`MAX_TOOL_ROUNDS`, default `5`) prevents infinite tool-calling loops.

## 🧪 Testing

Run offline unit tests (no API key required):

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
```

Run the live model smoke test:

```powershell
.\.venv\Scripts\python.exe live_test.py
```

## 📌 Sample Output

The application displays:

- Ticket ID
- Suggested category
- Tools called with arguments
- Tool results
- Drafted customer support reply

## 🎯 Learning Outcomes

Through this project, I learned:

- How to build an LLM-powered tool-calling agent.
- How to design and integrate multiple Python tools.
- How to implement multi-round tool execution.
- How to handle customer support workflows using AI.
- How to implement safety limits and offline tests.

## 💼 Internship

This project was built during the remote [AI Engineer Internship](https://www.skill-me-intern.in/internships/ai-engineer) at [SkillMe](https://www.skill-me-intern.in/).

Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe AI Engineer Internship](https://img.shields.io/static/v1?label=SkillMe&message=AI%20Engineer%20Internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=3741)

**Verified Proof of Work:**

https://www.skill-me-intern.in/portfolio.html?student_id=3741

---

## 👨‍💻 Author

**Kishan Srivastava**

GitHub: https://github.com/kishansrivastava77104-netizen

---

⭐ If you find this project useful, consider giving it a star!
