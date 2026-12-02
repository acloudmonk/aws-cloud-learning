"""Send signed requests to the capstone's default API Gateway endpoint."""

import argparse
import json
import math
import re
import statistics
import time
from collections import Counter
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest


READ_PATH = "/items/notebook"
MAX_SAMPLES = 20


def send_request(host, signer, method, path, payload=None):
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    request = AWSRequest(method=method, url=f"https://{host}{path}", data=payload, headers=headers)
    signer.add_auth(request)

    connection = HTTPSConnection(host, timeout=15)
    try:
        connection.request(method, path, body=payload, headers=dict(request.headers))
        result = connection.getresponse()
        return result.status, result.read()
    finally:
        connection.close()


def measure_reads(host, signer, samples):
    statuses = Counter()
    latencies_ms = []
    stop_reason = None
    for index in range(samples):
        started = time.perf_counter()
        try:
            status, _ = send_request(host, signer, "GET", READ_PATH)
        except (OSError, HTTPException):
            statuses["transport_error"] += 1
        else:
            statuses[str(status)] += 1
            if status == 200:
                latencies_ms.append((time.perf_counter() - started) * 1000)
            elif status in (401, 403, 429):
                stop_reason = f"Stopped after HTTP {status}"
                break

        if index + 1 < samples:
            time.sleep(1)

    attempted = sum(statuses.values())
    successful = len(latencies_ms)
    latency_summary = None
    if latencies_ms:
        latencies_ms.sort()
        p95_index = math.ceil(0.95 * successful) - 1
        latency_summary = {
            "median": round(statistics.median(latencies_ms), 2),
            "p95": round(latencies_ms[p95_index], 2),
            "max": round(latencies_ms[-1], 2),
        }

    return {
        "requested_samples": samples,
        "attempted": attempted,
        "successful": successful,
        "failure_rate_percent": round((attempted - successful) * 100 / attempted, 2),
        "status_counts": dict(statuses),
        "successful_latency_ms": latency_summary,
        "stop_reason": stop_reason,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("create", "read", "measure"))
    parser.add_argument("--url", required=True, help="ApiUrl stack output")
    parser.add_argument("--region", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--samples", type=int, help=f"Read attempts for measure (1–{MAX_SAMPLES}, default 10)")
    args = parser.parse_args()

    if args.samples is not None and (args.operation != "measure" or not 1 <= args.samples <= MAX_SAMPLES):
        parser.error(f"--samples must be between 1 and {MAX_SAMPLES} and is only for measure.")

    url = urlsplit(args.url)
    hostname_pattern = rf"[a-z0-9]+\.execute-api\.{re.escape(args.region)}\.amazonaws\.com(?:\.cn)?"
    if (
        url.scheme != "https"
        or not re.fullmatch(hostname_pattern, url.netloc)
        or url.path not in ("", "/")
        or url.query
        or url.fragment
    ):
        parser.error("Use the HTTPS ApiUrl output from your stack in the selected Region.")

    credentials = boto3.Session(profile_name=args.profile, region_name=args.region).get_credentials()
    if credentials is None:
        parser.error("No credentials found. Sign in to the named AWS profile first.")
    signer = SigV4Auth(credentials.get_frozen_credentials(), "execute-api", args.region)

    if args.operation == "measure":
        summary = measure_reads(url.netloc, signer, args.samples or 10)
        print(json.dumps(summary, indent=2))
        return 0 if summary["successful"] == summary["requested_samples"] else 1

    if args.operation == "create":
        payload = Path(__file__).with_name("examples").joinpath("notebook.json").read_bytes()
        status, body = send_request(url.netloc, signer, "POST", "/items", payload)
    else:
        status, body = send_request(url.netloc, signer, "GET", READ_PATH)
    print(f"HTTP {status}")
    print(body.decode("utf-8"))
    return 0 if 200 <= status < 300 else 1


if __name__ == "__main__":
    raise SystemExit(main())
