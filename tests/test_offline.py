import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from openai.types.chat import ChatCompletionMessage

from agent import parse_answer, run_agent
from config import ConfigError, get_settings
from main import load_tickets
from tools import classify_ticket_category, run_tool

TICKETS = {t["ticket_id"]: t for t in load_tickets()}


def make_tool_msg(*calls):
    tool_calls = []
    for idx, (name, args) in enumerate(calls):
        tool_calls.append({
            "id": f"call_{idx}",
            "type": "function",
            "function": {"name": name, "arguments": json.dumps(args)},
        })
    return ChatCompletionMessage(role="assistant", tool_calls=tool_calls)


def make_text_msg(text):
    return ChatCompletionMessage(role="assistant", content=text)


class FakeClient:
    def __init__(self, handler):
        self.handler = handler
        self.requests = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.requests.append(list(kwargs["messages"]))
        msg = self.handler(len(self.requests))
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


class TicketPilotTests(unittest.TestCase):
    def test_billing_classification(self):
        ticket = TICKETS["TKT-001"]
        text = ticket["subject"] + " " + ticket["body"]
        self.assertEqual(classify_ticket_category(text)["category"], "billing")

    def test_order_word_does_not_force_shipping(self):
        result = classify_ticket_category("I was charged twice for my order")
        self.assertEqual(result["category"], "billing")

    def test_multi_round_tool_loop(self):
        replies = [
            make_tool_msg(("lookup_order", {"order_id": "ORD-1003"})),
            make_tool_msg(("check_refund_eligibility", {"order_id": "ORD-1003"})),
            make_text_msg("CATEGORY: shipping\nREPLY:\nYour order is eligible for a refund."),
        ]
        client = FakeClient(lambda step: replies[step - 1])
        result = run_agent(client, "fake-model", TICKETS["TKT-003"])

        self.assertEqual([c["name"] for c in result["tool_calls"]], ["lookup_order", "check_refund_eligibility"])
        self.assertEqual(result["rounds"], 2)
        self.assertEqual(result["category"], "shipping")
        self.assertEqual(
            [m["role"] for m in client.requests[-1]],
            ["system", "user", "assistant", "tool", "assistant", "tool"],
        )

    def test_multiple_tools_in_same_round(self):
        args = {"order_id": "ORD-1001"}
        replies = [
            make_tool_msg(("lookup_order", args), ("check_refund_eligibility", args)),
            make_text_msg("done"),
        ]
        result = run_agent(FakeClient(lambda step: replies[step - 1]), "fake-model", TICKETS["TKT-012"])

        self.assertEqual(len(result["tool_calls"]), 2)
        self.assertEqual(result["rounds"], 1)

    def test_safety_cap(self):
        ticket = {
            "ticket_id": "TKT-LOOP",
            "subject": "Order check",
            "body": "Keep checking my order repeatedly.",
        }
        client = FakeClient(lambda step: make_tool_msg(("lookup_order", {"order_id": "ORD-9999"})))
        result = run_agent(client, "fake-model", ticket, max_rounds=5)

        self.assertTrue(result["capped"])
        self.assertEqual(len(result["tool_calls"]), 5)
        self.assertEqual(len(client.requests), 6)

    def test_invalid_tool_arguments(self):
        self.assertIn("error", run_tool("lookup_order", {"wrong": "x"}))
        self.assertIn("error", run_tool("lookup_order", ["x"]))
        self.assertIn("error", run_tool("lookup_order", {"order_id": "   "}))
        self.assertIn("error", run_tool("no_such_tool", {"order_id": "ORD-1001"}))

    def test_bad_json_from_model(self):
        bad_msg = ChatCompletionMessage(
            role="assistant",
            tool_calls=[{
                "id": "call_0",
                "type": "function",
                "function": {"name": "lookup_order", "arguments": "{bad json"},
            }],
        )
        replies = [bad_msg, make_text_msg("CATEGORY: other\nREPLY:\nCould not look that up.")]
        result = run_agent(FakeClient(lambda step: replies[step - 1]), "fake-model", TICKETS["TKT-009"])

        self.assertIn("error", result["tool_calls"][0]["result"])
        self.assertEqual(result["category"], "other")

    def test_parse_answer_case_insensitive(self):
        cat, reply = parse_answer("category: billing\nreply:\nPlease share your order ID.", "test")
        self.assertEqual(cat, "billing")
        self.assertEqual(reply, "Please share your order ID.")

    def test_parse_answer_without_reply_label(self):
        cat, reply = parse_answer("CATEGORY: bug\nWe are looking into this crash.", "crash")
        self.assertEqual(cat, "bug")
        self.assertEqual(reply, "We are looking into this crash.")

    def test_parse_answer_bold_markdown_labels(self):
        cat, reply = parse_answer("**CATEGORY**: shipping\n**REPLY**: **Sorry**, we are checking.", "late")
        self.assertEqual(cat, "shipping")
        self.assertEqual(reply, "**Sorry**, we are checking.")

    def test_config_rejects_placeholders(self):
        env = {"LLM_API_KEY": "your_api_key_here", "LLM_MODEL": "gpt-4o-mini"}
        with mock.patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ConfigError):
                get_settings()

        env = {"LLM_API_KEY": "sk-test", "LLM_MODEL": "your_model_name_here"}
        with mock.patch.dict(os.environ, env, clear=True):
            with self.assertRaises(ConfigError):
                get_settings()


if __name__ == "__main__":
    unittest.main()
