import json
import logging
from http import HTTPStatus

import psycopg


logger = logging.getLogger(__name__)


def respond(start_response, status, payload, extra_headers=()):
    body = json.dumps(payload).encode("utf-8")
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body)))]
    headers.extend(extra_headers)
    start_response(f"{status.value} {status.phrase}", headers)
    return [body]


def application(environ, start_response):
    if environ["REQUEST_METHOD"] != "GET":
        return respond(start_response, HTTPStatus.METHOD_NOT_ALLOWED, {"error": "Use GET"}, (("Allow", "GET"),))

    path = environ["PATH_INFO"]
    if path == "/health":
        return respond(start_response, HTTPStatus.OK, {"status": "alive"})
    if path not in ("/ready", "/items/notebook"):
        return respond(start_response, HTTPStatus.NOT_FOUND, {"error": "Route not found"})

    try:
        with psycopg.connect(connect_timeout=3, options="-c statement_timeout=3000") as connection:
            if path == "/ready":
                connection.execute("SELECT 1").fetchone()
                return respond(start_response, HTTPStatus.OK, {"status": "ready"})
            row = connection.execute(
                "SELECT item_id, name, quantity FROM items WHERE item_id = %s", ("notebook",)
            ).fetchone()
    except psycopg.Error as error:
        logger.warning("Inventory database request failed (%s)", type(error).__name__)
        return respond(start_response, HTTPStatus.SERVICE_UNAVAILABLE, {"error": "Database unavailable"})

    if row is None:
        return respond(start_response, HTTPStatus.NOT_FOUND, {"error": "Item not found"})
    return respond(start_response, HTTPStatus.OK, {"itemId": row[0], "name": row[1], "quantity": row[2]})
