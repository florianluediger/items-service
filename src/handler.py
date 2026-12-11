import base64
import json
import os
import re
import time
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

METRIC_NAMESPACE = os.environ["METRIC_NAMESPACE"]
METRIC_NAME = "ItemNotFound"

ITEM_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{1,64}")
MAX_NAME_LENGTH = 256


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
    if event.get("routeKey") == "POST /items":
        return create_item(event)
    return get_item(event)


def parse_body(event):
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    body = json.loads(raw)
    if not isinstance(body, dict):
        raise ValueError("Body muss ein JSON-Objekt sein")
    return body


def create_item(event):
    try:
        body = parse_body(event)
    except (ValueError, UnicodeDecodeError):
        return response(400, {"error": "Body muss ein gültiges JSON-Objekt sein"})

    item_id, name = body.get("id"), body.get("name")
    if not isinstance(item_id, str) or not ITEM_ID_PATTERN.fullmatch(item_id):
        return response(400, {"error": "id muss 1-64 Zeichen aus A-Z, a-z, 0-9, _ und - haben"})
    if not isinstance(name, str) or not 0 < len(name) <= MAX_NAME_LENGTH:
        return response(400, {"error": f"name muss ein String mit 1-{MAX_NAME_LENGTH} Zeichen sein"})

    try:
        TABLE.put_item(
            Item={"id": item_id, "name": name},
            ConditionExpression="attribute_not_exists(id)",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return response(409, {"error": f"Item {item_id} existiert bereits"})
        raise

    return response(201, {"id": item_id, "name": name})


def get_item(event):
    item_id = (event.get("pathParameters") or {}).get("id")
    if not item_id:
        return response(400, {"error": "id fehlt"})

    item = TABLE.get_item(Key={"id": item_id}).get("Item")
    if item is None:
        emit_metric(METRIC_NAME)
        return response(404, {"error": f"Item {item_id} nicht gefunden"})

    return response(200, item)
