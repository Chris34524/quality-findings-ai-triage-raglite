import json

def safe_json_loads(text: str) -> dict:
    """
    Best-effort JSON parsing:
    - strips whitespace
    - tries direct loads
    - tries to extract first {...} block if extra text appears
    """
    t = (text or "").strip()
    if not t:
        return {}
    try:
        return json.loads(t)
    except Exception:
        pass

    # try extract first JSON object
    start = t.find("{")
    end = t.rfind("}")
    if start != -1 and end != -1 and end > start:
        snippet = t[start:end+1]
        try:
            return json.loads(snippet)
        except Exception:
            return {}
    return {}