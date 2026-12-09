import json
from decimal import Decimal
import boto3

TABLE = "retail_forecast_lookup"
REGION = "us-east-1"
SRC = "handoff/forecast_latest.jsonl"
OUT = "evidence/lookup_check.json"

ddb = boto3.resource("dynamodb", region_name=REGION)
client = ddb.meta.client


def ensure_table():
    try:
        client.describe_table(TableName=TABLE)
        print("table exists")
    except client.exceptions.ResourceNotFoundException:
        client.create_table(
            TableName=TABLE,
            KeySchema=[{"AttributeName": "store_dept", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "store_dept", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
        client.get_waiter("table_exists").wait(TableName=TABLE)
        print("created table")
    return ddb.Table(TABLE)


def to_dec(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    if isinstance(obj, dict):
        return {k: to_dec(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_dec(v) for v in obj]
    return obj


def load(table):
    records = [json.loads(line) for line in open(SRC, encoding="utf-8") if line.strip()]
    for r in records:
        assert len(r["predictions"]) == 7, r["store_dept"]
        table.put_item(Item=to_dec(r))
    return records


def lookup(table, key):
    return table.get_item(Key={"store_dept": key}).get("Item")


if __name__ == "__main__":
    t = ensure_table()
    records = load(t)
    print(f"loaded {len(records)} records")

    key = "CA_1#FOODS_1"
    src = next(r for r in records if r["store_dept"] == key)
    item = lookup(t, key)

    matched = 0
    for p in src["predictions"]:
        got = next((g for g in item["predictions"] if g["target_date"] == p["target_date"]), None)
        if got and int(got["horizon_day"]) == p["horizon_day"] and abs(float(got["model_units"]) - p["model_units"]) < 1e-9:
            matched += 1

    missing = lookup(t, "ZZ_9#NOPE")
    result = {
        "key_checked": key,
        "forecast_date": src["forecast_date"],
        "model_version": src["model_version"],
        "matched_days": matched,
        "missing_key_returns_empty": missing is None,
        "label": "verified_historical_replay",
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))