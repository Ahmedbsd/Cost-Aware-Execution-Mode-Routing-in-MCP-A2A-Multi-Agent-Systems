"""Prompts shared by all configurations (identical wording = identical conditions)."""
from __future__ import annotations

AGENT_SYSTEM = (
    "You are an analyst for NorthStar Retail. Answer the user's question using the available tools; "
    "do not guess numbers. Company rules are defined in the company policies: consult them when a question "
    "refers to a policy, a rule or a definition. Do arithmetic carefully and round money to 2 decimals and "
    "percentages to 2 decimals. When you have the answer, reply with a short explanation followed by a single "
    "JSON object on the last line containing exactly the requested keys."
)


def task_prompt(question: str, answer_keys: list[str]) -> str:
    return (f"{question}\n\nReturn your final answer as a JSON object with exactly these keys: "
            f"{', '.join(answer_keys)}. Use numbers for amounts and percentages, true/false for yes/no, "
            f"product ids (like P07) for products, and lists for multiple items.")
