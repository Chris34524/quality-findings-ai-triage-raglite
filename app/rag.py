import json
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .llm_client import LLMClient

def run_rag_triage(llm: LLMClient, finding: dict, similar_cases: list) -> dict:
    user_prompt = build_user_prompt(finding, similar_cases)
    out = llm.chat_json(SYSTEM_PROMPT, user_prompt)

    actions = out.get("recommended_actions", [])
    if not isinstance(actions, list):
        actions = []

    # normalize shape
    out_norm = {
        "normalized_summary": (out.get("normalized_summary") or "").strip(),
        "category": (out.get("category") or "").strip(),
        "subcategory": (out.get("subcategory") or "").strip(),
        "severity_suggested": (out.get("severity_suggested") or "C").strip(),
        "recommended_actions": actions,
        "guardrails_notes": (out.get("guardrails_notes") or "").strip(),
        "recommended_actions_json": json.dumps(actions, ensure_ascii=False),
    }
    return out_norm