import io
import sys
import unittest
from contextlib import redirect_stderr
from unittest.mock import Mock, call, patch

from botocore.auth import SigV4Auth
from botocore.credentials import Credentials

import invoke_api


HOST = "example.execute-api.us-east-1.amazonaws.com"


class SignedClientTests(unittest.TestCase):
    def test_request_preserves_signing_and_payload(self):
        signer = SigV4Auth(Credentials("example", "example", "example"), "execute-api", "us-east-1")
        with patch("invoke_api.HTTPSConnection") as connection_factory:
            connection = connection_factory.return_value
            connection.getresponse.return_value.status = 201
            connection.getresponse.return_value.read.return_value = b"{}"
            self.assertEqual(invoke_api.send_request(HOST, signer, "POST", "/items", b"{}"), (201, b"{}"))
        request = connection.request.call_args
        self.assertEqual(request.args, ("POST", "/items"))
        self.assertEqual(request.kwargs["body"], b"{}")
        headers = request.kwargs["headers"]
        self.assertIn("/us-east-1/execute-api/aws4_request", headers["Authorization"])
        self.assertEqual(headers["X-Amz-Security-Token"], "example")
        connection.close.assert_called_once()

    def test_measurement_counts_failures_separately_from_latency(self):
        signer = Mock()
        with (
            patch("invoke_api.send_request", side_effect=[(200, b"{}"), (500, b"{}"), (200, b"{}")]) as send,
            patch("invoke_api.time.perf_counter", side_effect=[0, 0.08, 1.08, 2.08, 2.20]),
            patch("invoke_api.time.sleep") as sleep,
        ):
            summary = invoke_api.measure_reads(HOST, signer, 3)
        self.assertEqual(send.call_args_list, [call(HOST, signer, "GET", "/items/notebook")] * 3)
        self.assertEqual(sleep.call_args_list, [call(1), call(1)])
        self.assertEqual(summary["status_counts"], {"200": 2, "500": 1})
        self.assertEqual(summary["failure_rate_percent"], 33.33)
        self.assertEqual(summary["successful_latency_ms"], {"median": 100, "p95": 120, "max": 120})

    def test_throttling_stops_the_run(self):
        with (
            patch("invoke_api.send_request", return_value=(429, b"{}")) as send,
            patch("invoke_api.time.sleep") as sleep,
        ):
            summary = invoke_api.measure_reads(HOST, Mock(), 10)
        send.assert_called_once()
        sleep.assert_not_called()
        self.assertEqual(summary["attempted"], 1)
        self.assertEqual(summary["stop_reason"], "Stopped after HTTP 429")
        self.assertIsNone(summary["successful_latency_ms"])

    def test_transport_failure_is_counted_without_becoming_an_http_status(self):
        with patch("invoke_api.send_request", side_effect=TimeoutError):
            summary = invoke_api.measure_reads(HOST, Mock(), 1)
        self.assertEqual(summary["status_counts"], {"transport_error": 1})
        self.assertEqual(summary["failure_rate_percent"], 100)
        self.assertIsNone(summary["successful_latency_ms"])

    def test_sample_limit_and_read_only_mode_are_validated_before_sign_in(self):
        for operation, samples in (("measure", "0"), ("measure", "21"), ("create", "2")):
            with self.subTest(operation=operation, samples=samples):
                argv = ["invoke_api.py", operation, "--samples", samples, "--url", f"https://{HOST}",
                        "--region", "us-east-1", "--profile", "synthetic"]
                with (
                    patch.object(sys, "argv", argv),
                    patch("invoke_api.boto3.Session") as new_session,
                    redirect_stderr(io.StringIO()),
                    self.assertRaises(SystemExit) as exit_error,
                ):
                    invoke_api.main()
                self.assertEqual(exit_error.exception.code, 2)
                new_session.assert_not_called()
