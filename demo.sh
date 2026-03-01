#!/usr/bin/env bash
set -e
BASE_URL=${BASE_URL:-http://127.0.0.1:8000}

echo "Health:"
curl -s $BASE_URL/api/health

echo
echo "Seeding..."
python - <<'PY'
import json, requests
data = json.load(open("data/seed_findings.json","r",encoding="utf-8"))
for f in data:
    r = requests.post("http://127.0.0.1:8000/api/findings", json=f, timeout=180)
    r.raise_for_status()
print("seed_ok:", len(data))
PY

echo
echo "Posting a new finding:"
curl -s -X POST "$BASE_URL/api/findings" \
  -H "Content-Type: application/json" \
  -d '{"vin":"3FA6P0H7XGR999999","description":"Golpe y raya en fascia delantera derecha, posible daño de pintura.","severity":"C","station":"Detallado"}'

echo
echo "Similarity search:"
curl -s "$BASE_URL/api/findings/similar?text=rayas%20en%20fascia%20delantera&top_k=3"
echo