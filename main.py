import json
import sys

from openai import AuthenticationError, NotFoundError, OpenAI, OpenAIError

from agent import run_agent
from config import TICKETS_FILE, ConfigError, get_settings


def load_tickets() -> list:
    return json.loads(TICKETS_FILE.read_text(encoding="utf-8"))


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        settings = get_settings()
    except ConfigError as err:
        print(f"Config error: {err}")
        return 1

    try:
        tickets = load_tickets()
    except (OSError, json.JSONDecodeError) as err:
        print(f"Could not read tickets.json: {err}")
        return 1

    if len(sys.argv) > 1:
        target_id = sys.argv[1].strip().upper()
        tickets = [t for t in tickets if t["ticket_id"].upper() == target_id]
        if not tickets:
            print(f"Ticket ID '{target_id}' not found.")
            return 1

    client = OpenAI(
        api_key=settings["api_key"],
        base_url=settings["base_url"],
        max_retries=4,
        timeout=60,
    )

    failures = 0
    for ticket in tickets:
        print("-" * 60)
        print(f"{ticket['ticket_id']} | {ticket['subject']}")
        try:
            result = run_agent(client, settings["model"], ticket, settings["max_rounds"])
        except (AuthenticationError, NotFoundError) as err:
            print(f"API error: {err}")
            return 1
        except OpenAIError as err:
            print(f"API error: {err}")
            failures += 1
            continue

        print(f"Category: {result['category']}")
        if result["tool_calls"]:
            print("Tools:")
            for call in result["tool_calls"]:
                print(f"  [round {call['round']}] {call['name']}({json.dumps(call['args'])})")
        else:
            print("Tools: none")
        print(f"Reply:\n{result['reply']}\n")

    print(f"Finished: {len(tickets) - failures} ok, {failures} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
