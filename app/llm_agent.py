"""LLM-powered communication layer for MyLaluan AI.

The LLM is intentionally NOT used for safety-critical scoring. The rules engine
calculates severity and response pathway first. This module only turns the
verified decision package into clearer passenger, staff, and operations text.
If no API key is available or the LLM request fails, the app falls back to
safe deterministic templates so the demo remains reliable.
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Any


def _fallback_advisory(line: str, issue_type: str, affected_stations: List[str], severity: str) -> str:
    station_text = ", ".join(affected_stations)
    if severity == "Critical":
        urgency = "Passengers are strongly advised to consider alternative routes and allow significant additional travel time."
    elif severity == "High":
        urgency = "Passengers are advised to consider alternative routes and allow additional travel time."
    elif severity == "Medium":
        urgency = "Passengers are advised to allow extra travel time and follow station staff guidance."
    else:
        urgency = "Passengers may experience minor delays. Please follow station announcements."
    return (
        f"Service on the {line} is currently experiencing {issue_type.lower()} affecting {station_text}. "
        f"{urgency} Further updates will be provided once confirmed by operations."
    )


def _fallback_staff_instruction(severity: str, affected_stations: List[str], affected_interchanges: List[str]) -> str:
    station_text = ", ".join(affected_stations)
    if severity in ["High", "Critical"]:
        instruction = (
            f"Deploy additional staff to {station_text}. Prioritise passenger flow, platform monitoring, "
            "and clear wayfinding support."
        )
    elif severity == "Medium":
        instruction = f"Prepare staff guidance at {station_text}. Monitor crowding and update control centre if queue buildup appears."
    else:
        instruction = f"Monitor {station_text}. Update control centre if delay expands or crowding increases."
    if affected_interchanges:
        instruction += f" Interchange attention: {', '.join(affected_interchanges)}."
    return instruction


def _fallback_operations_brief(decision_package: Dict[str, Any]) -> str:
    return (
        f"{decision_package['severity']} disruption response selected for {decision_package['line']}. "
        f"The agent assessed {len(decision_package['affected_stations'])} affected station(s), "
        f"{len(decision_package['affected_interchanges'])} interchange point(s), "
        f"{decision_package['delay_minutes']}-minute delay, and {decision_package['weather_condition']} weather context. "
        f"Response pathway: {decision_package['response_pathway']}."
    )


def _fallback_response(decision_package: Dict[str, Any], reason: str = "Template fallback active") -> Dict[str, Any]:
    return {
        "passenger_advisory": _fallback_advisory(
            decision_package["line"],
            decision_package["issue_type"],
            decision_package["affected_stations"],
            decision_package["severity"],
        ),
        "staff_instruction": _fallback_staff_instruction(
            decision_package["severity"],
            decision_package["affected_stations"],
            decision_package["affected_interchanges"],
        ),
        "operations_brief": _fallback_operations_brief(decision_package),
        "llm_mode": "Template fallback",
        "llm_status": reason,
        "llm_provider": "None",
        "guardrails": [
            "Severity and escalation are determined by the rules engine, not the LLM.",
            "LLM output is grounded only on verified incident fields.",
            "Public-facing messages remain subject to human review or supervisor approval.",
        ],
    }


def _get_langchain_client():
    """Return a LangChain chat client if an OpenAI API key is available."""
    # Load .env if python-dotenv is installed. Failure is safe.
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except Exception:
        pass

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None, "OPENAI_API_KEY not found"

    try:
        from langchain_openai import ChatOpenAI
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        client = ChatOpenAI(
            model=model,
            temperature=0.2,
            max_retries=0,
            request_timeout=12,
        )
        return client, f"LangChain + OpenAI connected ({model})"
    except Exception as exc:
        return None, f"LangChain client unavailable: {exc}"


def generate_llm_outputs(decision_package: Dict[str, Any]) -> Dict[str, Any]:
    """Generate comms outputs using LangChain LLM, with deterministic fallback."""
    client, status = _get_langchain_client()
    if client is None:
        return _fallback_response(decision_package, status)

    compact_actions = [
        {"team": a.get("team"), "action": a.get("action"), "status": a.get("status")}
        for a in decision_package.get("actions", [])
    ]
    prompt = f"""
You are the LLM-powered Comms Agent inside MyLaluan AI, an agentic MRT/LRT disruption response coordinator.

IMPORTANT GUARDRAILS:
- Do not change severity, score, response pathway, affected stations, delay duration, or approval state.
- Do not invent causes, recovery time, official confirmation, safety instructions, or unavailable alternative routes.
- Use only the verified decision package below.
- Keep passenger message concise, clear, and suitable for public review.
- Keep staff instruction operational and concise.
- Return ONLY valid JSON with these keys:
  passenger_advisory, staff_instruction, operations_brief

Verified decision package:
{json.dumps({
    'line': decision_package['line'],
    'issue_type': decision_package['issue_type'],
    'time_period': decision_package['time_period'],
    'delay_minutes': decision_package['delay_minutes'],
    'weather_condition': decision_package['weather_condition'],
    'affected_stations': decision_package['affected_stations'],
    'affected_interchanges': decision_package['affected_interchanges'],
    'severity': decision_package['severity'],
    'score': decision_package['score'],
    'response_pathway': decision_package['response_pathway'],
    'approval_state': decision_package['approval_state'],
    'route_options': decision_package.get('route_options', []),
    'actions': compact_actions,
}, ensure_ascii=False)}
""".strip()

    try:
        response = client.invoke(prompt)
        content = getattr(response, "content", str(response)).strip()
        # Some models wrap JSON in code fences. Strip them safely.
        if content.startswith("```"):
            content = content.strip("`")
            if content.lower().startswith("json"):
                content = content[4:].strip()
        parsed = json.loads(content)
        return {
            "passenger_advisory": parsed.get("passenger_advisory") or _fallback_advisory(
                decision_package["line"], decision_package["issue_type"], decision_package["affected_stations"], decision_package["severity"]
            ),
            "staff_instruction": parsed.get("staff_instruction") or _fallback_staff_instruction(
                decision_package["severity"], decision_package["affected_stations"], decision_package["affected_interchanges"]
            ),
            "operations_brief": parsed.get("operations_brief") or _fallback_operations_brief(decision_package),
            "llm_mode": "LLM active",
            "llm_status": status,
            "llm_provider": "LangChain + OpenAI",
            "guardrails": [
                "Rules engine controls severity and escalation.",
                "LLM is restricted to grounded communication and briefing outputs.",
                "Human approval remains required for public-facing or safety-sensitive actions.",
            ],
        }
    except Exception as exc:
        return _fallback_response(decision_package, f"LLM failed, fallback used: {exc}")
