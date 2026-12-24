import re

REFUND_WINDOW_DAYS = 30

# Mock order records used by the tools
ORDERS = {
    "ORD-1001": {
        "status": "delivered",
        "delivery_status": "delivered 5 days ago",
        "days_since_delivery": 5,
        "amount": 2499,
    },
    "ORD-1002": {
        "status": "shipped",
        "delivery_status": "delayed at courier hub",
        "days_since_delivery": None,
        "amount": 1299,
    },
    "ORD-1003": {
        "status": "shipped",
        "delivery_status": "lost in transit",
        "days_since_delivery": None,
        "amount": 899,
    },
    "ORD-1004": {
        "status": "paid",
        "delivery_status": "not shipped",
        "days_since_delivery": None,
        "amount": 1999,
        "duplicate_charge": True,
    },
    "ORD-1005": {
        "status": "delivered",
        "delivery_status": "delivered 45 days ago",
        "days_since_delivery": 45,
        "amount": 3499,
    },
    "ORD-1006": {
        "status": "delivered",
        "delivery_status": "delivered 2 days ago",
        "days_since_delivery": 2,
        "amount": 1599,
    },
    "ORD-1007": {
        "status": "payment_failed",
        "delivery_status": "not shipped",
        "days_since_delivery": None,
        "amount": 749,
    },
    "ORD-1008": {
        "status": "shipped",
        "delivery_status": "in transit, on schedule",
        "days_since_delivery": None,
        "amount": 4299,
    },
}

# Ordered so billing/bug keywords win ties over shipping words
CATEGORY_KEYWORDS = {
    "billing": ["charged", "charge", "payment", "refund", "invoice", "money", "debited"],
    "bug": ["bug", "crash", "crashes", "error", "freezes", "not working", "login"],
    "shipping": [
        "shipping", "shipment", "delivery", "delivered",
        "tracking", "courier", "package", "parcel", "arrived",
    ],
}


def lookup_order(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if not order:
        return {"found": False, "order_id": order_id, "message": "No such order."}

    data = {
        "found": True,
        "order_id": order_id,
        "status": order["status"],
        "delivery_status": order["delivery_status"],
        "amount_inr": order["amount"],
    }
    if order.get("duplicate_charge"):
        data["duplicate_charge"] = True
    return data


def classify_ticket_category(text: str) -> dict:
    text = text.lower()
    scores = {}
    for category, words in CATEGORY_KEYWORDS.items():
        hits = 0
        for word in words:
            if re.search(rf"\b{re.escape(word)}\b", text):
                hits += 1
        scores[category] = hits

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        best = "other"
    return {"category": best, "keyword_scores": scores}


def check_refund_eligibility(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if not order:
        return {"order_id": order_id, "eligible": False, "reason": "Order not found."}

    days = order["days_since_delivery"]
    if order.get("duplicate_charge"):
        eligible = True
        reason = "Duplicate charge found; the extra charge is refundable."
    elif order["delivery_status"] == "lost in transit":
        eligible = True
        reason = "Parcel is lost in transit."
    elif order["status"] == "payment_failed":
        eligible = False
        reason = "Payment failed on our records; if money was debited, a human must verify."
    elif days is None:
        eligible = False
        reason = "Order has not been delivered yet."
    elif days <= REFUND_WINDOW_DAYS:
        eligible = True
        reason = f"Within the {REFUND_WINDOW_DAYS}-day refund window."
    else:
        eligible = False
        reason = f"The {REFUND_WINDOW_DAYS}-day refund window has passed."

    return {"order_id": order_id, "eligible": eligible, "reason": reason}


def escalate_to_human(reason: str) -> dict:
    return {
        "escalated": True,
        "reason": reason,
        "message": "Simulated: sent to a human agent.",
    }


TOOL_FUNCTIONS = {
    "lookup_order": lookup_order,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
    "escalate_to_human": escalate_to_human,
}


def make_tool_schema(name: str, description: str, param: str, param_description: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "required": [param],
                "properties": {
                    param: {"type": "string", "description": param_description},
                },
            },
        },
    }


TOOL_SCHEMAS = [
    make_tool_schema(
        "lookup_order",
        "Get status, delivery status and amount of an order. Use whenever an order ID is relevant.",
        "order_id",
        "Order ID such as ORD-1001",
    ),
    make_tool_schema(
        "classify_ticket_category",
        "Keyword-based category hint (billing, shipping, bug, or other). Call once per ticket and override it if needed.",
        "text",
        "Ticket subject and body",
    ),
    make_tool_schema(
        "check_refund_eligibility",
        "Check whether an order is eligible for a refund (does not issue one). Use for refund, duplicate charge, damaged, or lost item requests.",
        "order_id",
        "Order ID such as ORD-1001",
    ),
    make_tool_schema(
        "escalate_to_human",
        "Hand the ticket to a human agent for uncertain, risky, or complex cases.",
        "reason",
        "Why a human is needed",
    ),
]


def run_tool(name: str, args: dict) -> dict:
    func = TOOL_FUNCTIONS.get(name)
    if not func:
        return {"error": f"Unknown tool: {name}"}

    if not isinstance(args, dict) or len(args) != 1:
        return {"error": f"Invalid arguments for {name}: {args}"}

    value = next(iter(args.values()))
    if not isinstance(value, str) or not value.strip():
        return {"error": f"Invalid arguments for {name}: {args}"}

    try:
        return func(**args)
    except TypeError:
        return {"error": f"Invalid arguments for {name}: {args}"}
