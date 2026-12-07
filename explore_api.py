import requests
import json

BASE_URL = "https://poe.ninja/poe2/api/economy"

headers = {
    "User-Agent": "PoE2PriceChecker/0.1 (GitHub: asev96)"
}

params = {
    "league": "Standard",
    "type": "Currency"
}

response = requests.get(
    f"{BASE_URL}/exchange/current/overview",
    params=params,
    headers=headers,
    timeout=15
)

print("Status Code:", response.status_code)

response.raise_for_status()

data = response.json()

print("Top-level keys:", list(data.keys()))

print(json.dumps(data, indent=4))
