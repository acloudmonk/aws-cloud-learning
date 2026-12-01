"""Send a signed request to the capstone's default API Gateway endpoint."""

import argparse
import re
from http.client import HTTPSConnection
from pathlib import Path
from urllib.parse import urlsplit

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("create", "read"))
    parser.add_argument("--url", required=True, help="ApiUrl stack output")
    parser.add_argument("--region", required=True)
    parser.add_argument("--profile", required=True)
    args = parser.parse_args()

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

    if args.operation == "create":
        method, path = "POST", "/items"
        payload = Path(__file__).with_name("examples").joinpath("notebook.json").read_bytes()
        headers = {"Content-Type": "application/json"}
    else:
        method, path = "GET", "/items/notebook"
        payload = None
        headers = {}

    credentials = boto3.Session(profile_name=args.profile, region_name=args.region).get_credentials()
    if credentials is None:
        parser.error("No credentials found. Sign in to the named AWS profile first.")
    request = AWSRequest(method=method, url=f"https://{url.netloc}{path}", data=payload, headers=headers)
    SigV4Auth(credentials.get_frozen_credentials(), "execute-api", args.region).add_auth(request)

    connection = HTTPSConnection(url.netloc, timeout=15)
    try:
        connection.request(method, path, body=payload, headers=dict(request.headers))
        result = connection.getresponse()
        print(f"HTTP {result.status}")
        print(result.read().decode("utf-8"))
        return 0 if 200 <= result.status < 300 else 1
    finally:
        connection.close()


if __name__ == "__main__":
    raise SystemExit(main())
