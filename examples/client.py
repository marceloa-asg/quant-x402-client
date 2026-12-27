"""Minimal x402 v2 Python client for Quant x402 API.

Default `--check` mode performs read-only discovery, free 422 validation, and
402 challenge inspection ($0 spent). Pass `--pay --route <name> --portfolio-id <id>`
to execute a real Base Mainnet USDC call via the Coinbase CLI.
"""

from __future__ import annotations

import argparse
import base64
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx

DEFAULT_BASE_URL = "https://quant-x402-api.fly.dev"
PAYLOADS_DIR = Path(__file__).resolve().parent / "payloads"

ROUTES: dict[str, tuple[str, str]] = {
    "plan-success": ("/v1/options/plan-success", "plan_success.json"),
    "stress-test": ("/v1/options/stress-test", "stress_test.json"),
    "volatility-macro": ("/v1/regime/volatility-macro", "volatility_macro.json"),
}


def decode_b64_header(value: str) -> dict[str, Any]:
    """Decode a Base64-encoded JSON x402 header."""
    return json.loads(base64.b64decode(value).decode("utf-8"))


def load_payload(route_key: str) -> dict[str, Any]:
    """Load the sample JSON request payload for a route key."""
    _, filename = ROUTES[route_key]
    return json.loads((PAYLOADS_DIR / filename).read_text(encoding="utf-8"))


def run_free_checks(client: httpx.Client, base_url: str) -> None:
    """Verify discovery endpoints, free 422 validation, and all three 402 challenges ($0)."""
    root = client.get(f"{base_url}/")
    root.raise_for_status()
    root_data = root.json()
    print(f"ROOT OK: {root_data['service']} v{root_data['version']} ({root_data['network']})")

    health = client.get(f"{base_url}/health")
    health.raise_for_status()
    h = health.json()
    print(f"HEALTH OK: status={h['status']} network={h['network']} asset={h['asset_symbol']}")

    catalog = client.get(f"{base_url}/catalog")
    catalog.raise_for_status()
    print(f"CATALOG OK: {len(catalog.json()['endpoints'])} endpoints")

    bad = client.post(f"{base_url}/v1/options/plan-success", json={"invalid": True})
    if bad.status_code != 422:
        raise RuntimeError(f"Expected free 422 validation, got HTTP {bad.status_code}")
    print("FREE 422 OK: invalid payload rejected at $0 cost")

    for route_key, (path, _) in ROUTES.items():
        resp = client.post(f"{base_url}{path}", json=load_payload(route_key))
        if resp.status_code != 402:
            raise RuntimeError(f"{path}: expected HTTP 402, got {resp.status_code}")
        raw_pr = resp.headers["PAYMENT-REQUIRED"]
        pr = decode_b64_header(raw_pr)
        acc = pr["accepts"][0]
        print(
            f"402 OK: {path} | amount={acc['amount']} | network={acc['network']} "
            f"| pr_bytes={len(raw_pr)} | bazaar={'bazaar' in pr.get('extensions', {})}"
        )


def run_paid_call(
    client: httpx.Client,
    base_url: str,
    route_key: str,
    portfolio_id: str,
) -> None:
    """Fetch 402 challenge, pay exact fee via `coinbase x402 pay`, and print response."""
    path, _ = ROUTES[route_key]
    payload = load_payload(route_key)

    unpaid = client.post(f"{base_url}{path}", json=payload)
    if unpaid.status_code != 402:
        raise RuntimeError(f"{path}: expected HTTP 402, got {unpaid.status_code}")
    challenge = decode_b64_header(unpaid.headers["PAYMENT-REQUIRED"])
    acc = challenge["accepts"][0]
    exact_amount = str(acc["amount"])

    cmd = [
        "coinbase",
        "x402",
        "pay",
        f"portfolio_id={portfolio_id}",
        f"scheme={acc['scheme']}",
        f"network={acc['network']}",
        f"asset={acc['asset']}",
        f"pay_to={acc['payTo']}",
        f"amount={exact_amount}",
        f"max_amount={exact_amount}",
        f"max_timeout_seconds:={int(acc['maxTimeoutSeconds'])}",
        f"x402_version:={int(challenge['x402Version'])}",
        f"extra:={json.dumps(acc['extra'], separators=(',', ':'))}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"coinbase x402 pay failed: {(res.stderr or res.stdout)[:400]}")
    payment_header = json.loads(res.stdout)["payment_header"]

    paid = client.post(
        f"{base_url}{path}",
        json=payload,
        headers={"PAYMENT-SIGNATURE": payment_header},
    )
    paid.raise_for_status()
    receipt = decode_b64_header(paid.headers["PAYMENT-RESPONSE"])
    print("PAYMENT-RESPONSE:", json.dumps(receipt, indent=2))
    print("RESULT:", json.dumps(paid.json(), indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Quant x402 API v2 client example")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--check", action="store_true", help="Run free discovery & 402 checks")
    parser.add_argument("--pay", action="store_true", help="Execute a paid call via Coinbase CLI")
    parser.add_argument("--route", choices=sorted(ROUTES), default="plan-success")
    parser.add_argument("--portfolio-id", default="", help="Coinbase funding portfolio UUID")
    args = parser.parse_args(argv)

    base_url = str(args.base_url).rstrip("/")
    with httpx.Client(timeout=45.0) as client:
        if args.pay:
            if not args.portfolio_id:
                print("ERROR: --portfolio-id is required with --pay", file=sys.stderr)
                return 2
            run_paid_call(client, base_url, args.route, args.portfolio_id)
            return 0
        run_free_checks(client, base_url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
