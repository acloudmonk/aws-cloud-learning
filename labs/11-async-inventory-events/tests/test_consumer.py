import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from botocore.exceptions import ClientError

from src.consumer import lambda_handler


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
INVENTORY_EVENT = json.loads((EXAMPLES / "inventory-added.json").read_text(encoding="utf-8"))
RETRY_EVENT = json.loads((EXAMPLES / "retry-demo.json").read_text(encoding="utf-8"))


def record(message_id, body):
    return {"messageId": message_id, "body": json.dumps(body)}


class InventoryConsumerTests(unittest.TestCase):
    def setUp(self):
        self.receipts = {}
        self.enterContext(patch.dict(os.environ, {"SIMULATE_RETRY_FAILURE": "false"}))
        self.table = self.enterContext(patch("src.consumer.receipt_table")).return_value
        self.table.put_item.side_effect = self.store_receipt

    def store_receipt(self, *, Item, ConditionExpression):
        self.assertEqual(ConditionExpression, "attribute_not_exists(eventId)")
        event_id = Item["eventId"]
        if event_id in self.receipts:
            raise ClientError({"Error": {"Code": "ConditionalCheckFailedException"}}, "PutItem")
        self.receipts[event_id] = Item

    def consume(self, *records):
        return lambda_handler({"Records": records}, None)["batchItemFailures"]

    def test_records_event_receipt(self):
        self.assertEqual(self.consume(record("msg-1", INVENTORY_EVENT)), [])
        self.assertEqual(self.receipts, {INVENTORY_EVENT["eventId"]: INVENTORY_EVENT})

    def test_duplicate_with_another_sqs_message_id_keeps_original_receipt(self):
        changed = {**INVENTORY_EVENT, "quantity": 99}
        failures = self.consume(record("msg-1", INVENTORY_EVENT), record("msg-2", changed))
        self.assertEqual(failures, [])
        self.assertEqual(self.receipts, {INVENTORY_EVENT["eventId"]: INVENTORY_EVENT})
        self.assertEqual(self.table.put_item.call_count, 2)

    def test_partial_failure_retries_only_failed_message(self):
        with patch.dict(os.environ, {"SIMULATE_RETRY_FAILURE": "true"}):
            failures = self.consume(record("msg-failed", RETRY_EVENT), record("msg-ok", INVENTORY_EVENT))
        self.assertEqual(failures, [{"itemIdentifier": "msg-failed"}])
        self.assertEqual(self.receipts, {INVENTORY_EVENT["eventId"]: INVENTORY_EVENT})

    def test_redriven_event_succeeds_when_simulated_error_is_removed(self):
        with patch.dict(os.environ, {"SIMULATE_RETRY_FAILURE": "true"}):
            self.assertEqual(self.consume(record("old-id", RETRY_EVENT)), [{"itemIdentifier": "old-id"}])
        self.assertEqual(self.receipts, {})
        self.assertEqual(self.consume(record("new-id", RETRY_EVENT)), [])
        self.assertEqual(self.consume(record("duplicate-id", RETRY_EVENT)), [])
        self.assertEqual(self.receipts, {RETRY_EVENT["eventId"]: RETRY_EVENT})

    def test_malformed_json_and_invalid_quantity_are_reported(self):
        failures = self.consume(
            {"messageId": "bad-json", "body": "{"},
            record("bad-quantity", {**INVENTORY_EVENT, "quantity": True}),
        )
        self.assertEqual(failures, [{"itemIdentifier": "bad-json"}, {"itemIdentifier": "bad-quantity"}])
        self.table.put_item.assert_not_called()

    def test_unexpected_dynamodb_error_is_retried(self):
        self.table.put_item.side_effect = ClientError({"Error": {"Code": "InternalServerError"}}, "PutItem")
        self.assertEqual(self.consume(record("msg-1", INVENTORY_EVENT)), [{"itemIdentifier": "msg-1"}])
