import csv
import json
import urllib.request
import urllib.error
import sys

# ── Config ───────────────────────────────────────────────────────────────────
ES_HOST    = "http://localhost:9200"
INDEX_NAME = "asteroids"
CSV_FILE   = "dataset.csv"
BATCH_SIZE = 5_000        # documents par requête bulk

# Colonnes booléennes : Y/N → true/false
BOOL_FIELDS = {"neo", "pha"}

# Colonnes à typer en entier
INT_FIELDS  = {"spkid", "epoch_mjd"}

# Colonnes de type date au format YYYYMMDD.xxxxxxx → YYYY-MM-DD
DATE_FIELDS = {"epoch_cal", "tp_cal"}

# Toutes les autres colonnes numériques → float
FLOAT_FIELDS = {
    "H", "diameter", "albedo", "diameter_sigma",
    "e", "a", "q", "i", "om", "w", "ma", "ad", "n",
    "epoch", "tp", "per", "per_y", "moid", "moid_ld", "rms",
    "sigma_e", "sigma_a", "sigma_q", "sigma_i", "sigma_om",
    "sigma_w", "sigma_ma", "sigma_ad", "sigma_n", "sigma_tp", "sigma_per",
}

# ── Helpers ───────────────────────────────────────────────────────────────────
def convert_value(field, raw):
    """Convertit une valeur brute selon le type attendu du champ."""
    if raw == "" or raw is None:
        return None

    if field in BOOL_FIELDS:
        return raw.strip().upper() == "Y"

    if field in INT_FIELDS:
        try:
            return int(raw)
        except ValueError:
            return None

    if field in DATE_FIELDS:
        try:
            # "20200531.0000000" → on prend juste les 8 premiers chiffres
            digits = raw.strip().split(".")[0]   # "20200531"
            return f"{digits[:4]}-{digits[4:6]}-{digits[6:8]}"  # "2020-05-31"
        except (ValueError, IndexError):
            return None

    if field in FLOAT_FIELDS:
        try:
            return float(raw)
        except ValueError:
            return None

    return raw.strip() if isinstance(raw, str) else raw


def bulk_request(lines):
    """Envoie un batch NDJSON à l'API Bulk d'Elasticsearch."""
    body = "\n".join(lines) + "\n"
    req  = urllib.request.Request(
        f"{ES_HOST}/{INDEX_NAME}/_bulk",
        data=body.encode("utf-8"),
        headers={"Content-Type": "application/x-ndjson"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            if result.get("errors"):
                # Affiche seulement le 1er item en erreur pour ne pas flooder
                for item in result["items"]:
                    if "error" in item.get("index", {}):
                        print(f"  ⚠  Erreur doc : {item['index']['error']}", file=sys.stderr)
                        break
    except urllib.error.HTTPError as e:
        print(f"  ✗  HTTP {e.code} : {e.read().decode()}", file=sys.stderr)


# ── Pipeline principal ────────────────────────────────────────────────────────
def main():
    print(f"Lecture de {CSV_FILE}…")

    action_meta = json.dumps({"index": {}})  # l'index est déjà dans l'URL
    batch       = []
    total       = 0
    errors      = 0

    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            doc = {field: convert_value(field, value)
                   for field, value in row.items()}

            # Ligne action + ligne document (format NDJSON bulk)
            batch.append(action_meta)
            batch.append(json.dumps(doc, ensure_ascii=False))
            total += 1

            if len(batch) >= BATCH_SIZE * 2:   # *2 car 1 meta + 1 doc par doc
                bulk_request(batch)
                batch = []
                print(f"  {total:>8,} documents indexés…", end="\r")

    # Dernier batch
    if batch:
        bulk_request(batch)

    print(f"\n✓ Terminé — {total:,} documents envoyés.")


if __name__ == "__main__":
    main()