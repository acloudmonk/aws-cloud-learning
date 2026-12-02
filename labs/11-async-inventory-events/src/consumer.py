import json
import logging
import os
import re
from functools import lru_cache

import boto3
from botocore.exceptions import ClientError


IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
RETRY_DEMO_EVENT_ID = "inventory-retry-1"
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


@lru_cache(maxsize=1)
def receipt_table():
    return boto3.resource("dynamodb").Table(os.environ["RECEIPT_TABLE_NAME"])


def parse_event(body):
    event = json.loads(body)
    if not isinstance(event, dict) or event.get("eventType") != "InventoryAdded":
        raise ValueError("Expected an InventoryAdded event.")

    event_id = event.get("eventId")
    item_id = event.get("itemId")
    quantity = event.get("quantity")
    if any(
        not isinstance(value, str) or IDENTIFIER.fullmatch(value) is None
        for value in (event_id, item_id)
    ):
        raise ValueError("Invalid event or item ID.")
    if type(quantity) is not int or not 1 <= quantity <= 1_000_000:
        raise ValueError("Invalid inventory quantity.")

    return {
        "eventId": event_id,
        "eventType": event["eventType"],
        "itemId": item_id,
        "quantity": quantity,
    }


def process_record(record):
    receipt = parse_event(record["body"])
    if receipt["eventId"] == RETRY_DEMO_EVENT_ID and os.environ.get("SIMULATE_RETRY_FAILURE") == "true":
        raise RuntimeError("Simulated retry failure.")

    try:
        receipt_table().put_item(Item=receipt, ConditionExpression="attribute_not_exists(eventId)")
    except ClientError as error:
        if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        logger.info("Duplicate inventory event acknowledged")
        return

    logger.info("Inventory event receipt recorded")


def lambda_handler(event, context):
    failures = []
    for record in event["Records"]:
        try:
            process_record(record)
        except Exception as error:
            # Standard SQS can retry failed records independently of successful records.
            logger.warning("Inventory event failed (%s)", type(error).__name__)
            failures.append({"itemIdentifier": record["messageId"]})

    return {"batchItemFailures": failures}
