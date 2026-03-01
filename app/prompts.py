CATEGORIES = [
  "Components & Raw Material",
  "Manufacturing / Assembly Process",
  "Performance & Functionality",
  "Finish & Aesthetics",
  "Documentation & Traceability",
]

SYSTEM_PROMPT = """You are a quality triage assistant for automotive manufacturing.
Return STRICT JSON only. No markdown. No extra text.

You MUST output these keys:
- normalized_summary (string, <= 30 words)
- category (one of the allowed categories)
- subcategory (string, <= 4 words)
- severity_suggested ("A"|"B"|"C")
- recommended_actions (array of 3-6 short strings)
- guardrails_notes (string)

Guardrails:
- If ambiguous, choose conservative severity ("C") and state missing info in guardrails_notes.
- Do NOT invent facts; use only input + retrieved similar cases.
- Actions must be measurable and shop-floor friendly.
"""

def build_user_prompt(finding: dict, similar_cases: list) -> str:
    allowed = "\n".join([f"- {c}" for c in CATEGORIES])

    sim_txt = ""
    if similar_cases:
        sim_txt = "SIMILAR HISTORICAL CASES (top matches):\n"
        for s in similar_cases:
            sim_txt += f"- severity={s.get('severity')} station={s.get('station')} desc={s.get('description')}\n"

    return f"""ALLOWED CATEGORIES:
{allowed}

INPUT FINDING:
VIN: {finding.get('vin')}
Severity (reported): {finding.get('severity')}
Station: {finding.get('station')}
Description: {finding.get('description')}

{sim_txt}

Now produce the JSON triage.
"""