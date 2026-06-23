"""
Script d'import des intents portfolio via l'API.
Usage: python import_intents.py [--base-url http://localhost:8000]
"""

import json
import sys
import requests

BASE_URL = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--base-url" else "http://localhost:8000"


def import_intents():
    with open("intents_portfolio.json", encoding="utf-8") as f:
        intents = json.load(f)

    print(f"Importation de {len(intents)} intents vers {BASE_URL}...")

    resp = requests.post(f"{BASE_URL}/admin/intents/bulk", json=intents)
    resp.raise_for_status()
    result = resp.json()
    print(f"OK — {result['created']} intent(s) créé(s) : {result['ids']}")

    print("Lancement de l'entraînement des modèles NLU...")
    resp = requests.post(f"{BASE_URL}/admin/train/build_models")
    resp.raise_for_status()
    print(f"Entraînement lancé : {resp.json()}")

    print("\nTerminé. Les intents sont prêts.")


if __name__ == "__main__":
    import_intents()
