import json
import os
import re
import time
from decimal import Decimal

import boto3

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

METRIC_NAMESPACE = os.environ["METRIC_NAMESPACE"]
METRIC_NAME = "ItemNotFound"

ITEM_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def emit_metric(name: str, value: float = 1) -> None:
    """Custom Metric via Embedded Metric Format (kein PutMetricData-Recht nötig)."""
    print(json.dumps({
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": METRIC_NAMESPACE,
                "Dimensions": [[]],
                "Metrics": [{"Name": name, "Unit": "Count"}],
            }],
        },
        name: value,
    }))


def _json_default(value):
    # DynamoDB liefert Zahlen als Decimal.
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    raise TypeError(f"{type(value).__name__} ist nicht JSON-serialisierbar")


def response(status: int, body: dict) -> dict:
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=_json_default),
    }


def handler(event, context):
    item_id = (event.get("pathParameters") or {}).get("id")
    if not item_id:
        return response(400, {"error": "id fehlt"})
    if not ITEM_ID_PATTERN.match(item_id):
        return response(400, {"error": "id darf nur A-Z, a-z, 0-9, _ und - enthalten (max. 64 Zeichen)"})

    item = TABLE.get_item(Key={"id": item_id}).get("Item")
    if item is None:
        emit_metric(METRIC_NAME)
        return response(404, {"error": f"Item {item_id} nicht gefunden"})

    return response(200, item)
