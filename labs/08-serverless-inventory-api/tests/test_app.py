import json
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from botocore.exceptions import ClientError

from src.app import lambda_handler


SAMPLE = json.loads(
    (Path(__file__).resolve().parents[1] / "examples" / "notebook.json").read_text(encoding="utf-8")
)


class InventoryApiTests(unittest.TestCase):
    def setUp(self):
        table_provider = self.enterContext(patch("src.app.inventory_table"))
        self.table = table_provider.return_value

    def create_event(self, body):
        return {"routeKey": "POST /items", "body": body, "isBase64Encoded": False}

    def read_event(self, item_id):
        return {"routeKey": "GET /items/{itemId}", "pathParameters": {"itemId": item_id}}

    def test_create_uses_a_conditional_write(self):
        result = lambda_handler(self.create_event(json.dumps(SAMPLE)), None)
        self.assertEqual(result["statusCode"], 201)
        self.assertEqual(json.loads(result["body"]), SAMPLE)
        self.table.put_item.assert_called_once_with(
            Item=SAMPLE, ConditionExpression="attribute_not_exists(itemId)"
        )

    def test_duplicate_is_a_conflict(self):
        self.table.put_item.side_effect = ClientError(
            {"Error": {"Code": "ConditionalCheckFailedException"}}, "PutItem"
        )
        result = lambda_handler(self.create_event(json.dumps(SAMPLE)), None)
        self.assertEqual(result["statusCode"], 409)

    def test_invalid_input_does_not_write(self):
        invalid_bodies = ("{", "[]", json.dumps({**SAMPLE, "quantity": True}))
        for body in invalid_bodies:
            with self.subTest(body=body):
                result = lambda_handler(self.create_event(body), None)
                self.assertEqual(result["statusCode"], 400)
        self.table.put_item.assert_not_called()

    def test_read_serializes_the_dynamodb_number(self):
        self.table.get_item.return_value = {"Item": {**SAMPLE, "quantity": Decimal("8")}}
        result = lambda_handler(self.read_event("notebook"), None)
        self.assertEqual(result["statusCode"], 200)
        self.assertEqual(json.loads(result["body"]), SAMPLE)
        self.table.get_item.assert_called_once_with(Key={"itemId": "notebook"}, ConsistentRead=True)

    def test_missing_item_is_not_found(self):
        self.table.get_item.return_value = {}
        result = lambda_handler(self.read_event("missing"), None)
        self.assertEqual(result["statusCode"], 404)

    def test_invalid_key_does_not_read(self):
        result = lambda_handler(self.read_event("bad key"), None)
        self.assertEqual(result["statusCode"], 400)
        self.table.get_item.assert_not_called()
