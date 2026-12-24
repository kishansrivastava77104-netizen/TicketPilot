import sys

from openai import OpenAI, OpenAIError

from agent import run_agent
from config import ConfigError, get_settings
from main import load_tickets


def run_ticket(client, model: str, tickets: dict, ticket_id: str, max_rounds: int):
    result = run_agent(client, model, tickets[ticket_id], max_rounds)
    tool_names = [c["name"] for c in result["tool_calls"]]
    print(
        f"\n{ticket_id}: category={result['category']} tools={tool_names} "
        f"rounds={result['rounds']} capped={result['capped']}"
    )
    return result, tool_names


def report(label: str, passed: bool) -> bool:
    status = "PASS" if passed else "FAIL"
    print(f"{status} - {label}")
    return passed


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        settings = get_settings()
    except ConfigError as err:
        print(f"Config error: {err}")
        return 1

    client = OpenAI(
        api_key=settings["api_key"],
        base_url=settings["base_url"],
        max_retries=4,
        timeout=60,
    )
    tickets = {t["ticket_id"]: t for t in load_tickets()}
    tickets["TKT-LOOP"] = {
        "ticket_id": "TKT-LOOP",
        "subject": "Check all orders",
        "customer_email": "x@example.com",
        "body": "Check ORD-1001 to ORD-1008 one at a time, only one tool call per reply.",
    }

    checks = []
    try:
        res, _ = run_ticket(client, settings["model"], tickets, "TKT-001", settings["max_rounds"])
        checks.append(report("TKT-001 classified as billing", res["category"] == "billing"))

        _, tools_2 = run_ticket(client, settings["model"], tickets, "TKT-002", settings["max_rounds"])
        checks.append(report("TKT-002 calls lookup_order", "lookup_order" in tools_2))

        _, tools_3 = run_ticket(client, settings["model"], tickets, "TKT-003", settings["max_rounds"])
        checks.append(report(
            "TKT-003 calls lookup_order and check_refund_eligibility",
            {"lookup_order", "check_refund_eligibility"} <= set(tools_3),
        ))
        checks.append(report("TKT-003 uses at least 2 distinct tools", len(set(tools_3)) >= 2))

        res_loop, _ = run_ticket(client, settings["model"], tickets, "TKT-LOOP", 1)
        checks.append(report("TKT-LOOP hits safety cap", res_loop["capped"]))

        res_7, _ = run_ticket(client, settings["model"], tickets, "TKT-007", settings["max_rounds"])
        checks.append(report("TKT-007 checkout crash classified as bug", res_7["category"] == "bug"))
    except OpenAIError as err:
        print(f"API error: {err}")
        return 1

    passed = sum(checks)
    print(f"\nPassed {passed}/{len(checks)} checks.")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
