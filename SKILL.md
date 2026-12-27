---
name: quant-x402-api
description: >-
  Pay-per-call quantitative options probability, portfolio stress-test, and
  VIX/macro Shannon-entropy API over x402 v2 (USDC on Base Mainnet eip155:8453).
---

# Quant x402 API

Pure-compute quantitative calculation utility accepting caller-supplied inputs only.
Base URL: `https://quant-x402-api.fly.dev` · Terms: `https://quant-x402-api.fly.dev/terms`

## Endpoints

| Method & Path | Price (USDC) | Base Units | Purpose |
| :--- | :---: | :---: | :--- |
| `POST /v1/options/plan-success` | `$0.01` | `10000` | Options probability & EV simulator (Black-Scholes antithetic Monte Carlo with Brownian-bridge intraday barriers) |
| `POST /v1/options/stress-test` | `$0.005` | `5000` | Multi-position portfolio stress test (up to 50 positions) with delta/gamma MtM, intrinsic loss floors, and equity-floor distances |
| `POST /v1/regime/volatility-macro` | `$0.005` | `5000` | VIX term-structure regime (`VIX9D`/`VIX`/`VIX3M`, 252d percentile), prediction-market Shannon entropy, and Treasury yield-curve spreads |

Free endpoints: `GET /`, `GET /health`, `GET /catalog`, `GET /docs`, `GET /terms`, `GET /llms.txt`, `GET /SKILL.md`.

## x402 v2 Call Flow

1. **Free pre-validation:** Invalid schemas, `NaN`/`Infinity`, or bodies `> 64 KiB` return HTTP `422` / `413` before payment verification (`$0`).
2. **Fetch challenge:** `POST` JSON to `https://quant-x402-api.fly.dev<path>` without payment headers to receive HTTP `402` with Base64 `PAYMENT-REQUIRED` (`x402Version: 2`).
3. **Sign payment:** Construct an exact USDC authorization on `eip155:8453` (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`) matching `accepts[0]` exactly:
   ```bash
   coinbase x402 pay \
     portfolio_id=<your-portfolio-id> \
     scheme=exact \
     network=eip155:8453 \
     asset=0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 \
     pay_to=<accepts[0].payTo> \
     amount=<accepts[0].amount> \
     max_amount=<accepts[0].amount> \
     max_timeout_seconds:=60 \
     x402_version:=2 \
     extra:='{"name":"USD Coin","version":"2"}'
   ```
4. **Execute paid call:** Retry the exact same `POST` with `PAYMENT-SIGNATURE: <base64-payload>` (legacy `X-PAYMENT` also accepted). Receive `200 OK` JSON and Base64 `PAYMENT-RESPONSE`.

## Minimal Request Examples

- `examples/payloads/plan_success.json` → `POST /v1/options/plan-success`
- `examples/payloads/stress_test.json` → `POST /v1/options/stress-test`
- `examples/payloads/volatility_macro.json` → `POST /v1/regime/volatility-macro`

Always treat outputs as mathematical simulations only — never as financial or investment advice.
