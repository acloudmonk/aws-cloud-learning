import json
import os
import re
from functools import lru_cache

import boto3
from botocore.exceptions import ClientError


ITEM_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


@lru_cache(maxsize=1)
def inventory_table():
    return boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


def response(status, body):
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body),
    }


def valid_item_id(value):
    return isinstance(value, str) and ITEM_ID.fullmatch(value) is not None


def create_item(event):
    if event.get("isBase64Encoded"):
        return response(400, {"error": "Send a plain JSON object."})

    try:
        data = json.loads(event.get("body") or "")
    except (TypeError, ValueError):
        return response(400, {"error": "Send a valid JSON object."})
    if not isinstance(data, dict):
        return response(400, {"error": "Send a valid JSON object."})

    item_id = data.get("itemId")
    name = data.get("name")
    quantity = data.get("quantity")
    if not valid_item_id(item_id):
        return response(400, {"error": "itemId must use 1 to 64 lowercase letters, digits, or hyphens and start with a letter or digit."})
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        return response(400, {"error": "name must contain 1 to 100 characters."})
    if type(quantity) is not int or not 0 <= quantity <= 1_000_000:
        return response(400, {"error": "quantity must be an integer from 0 to 1000000."})

    item = {"itemId": item_id, "name": name.strip(), "quantity": quantity}
    try:
        inventory_table().put_item(Item=item, ConditionExpression="attribute_not_exists(itemId)")
    except ClientError as error:
        if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        return response(409, {"error": "An item with that ID already exists."})
    return response(201, item)


def read_item(event):
    item_id = (event.get("pathParameters") or {}).get("itemId")
    if not valid_item_id(item_id):
        return response(400, {"error": "Enter a valid item ID."})

    item = inventory_table().get_item(Key={"itemId": item_id}, ConsistentRead=True).get("Item")
    if item is None:
        return response(404, {"error": "Item not found."})

    # The DynamoDB resource returns Number attributes as Decimal values.
    return response(200, {"itemId": item["itemId"], "name": item["name"], "quantity": int(item["quantity"])})


def lambda_handler(event, context):
    route = event.get("routeKey")
    if route == "POST /items":
        result = create_item(event)
    elif route == "GET /items/{itemId}":
        result = read_item(event)
    else:
        return response(404, {"error": "Route not found."})

    print(f"Inventory route {route} returned {result['statusCode']}")
    return result
