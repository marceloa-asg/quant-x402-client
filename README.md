# Quant x402 API — Client Examples & Agent Skill

Public integration examples, sample payloads, and a drop-in Agent Skill (`SKILL.md`) for **[Quant x402 API](https://quant-x402-api.fly.dev)** — a stateless, pure-compute **x402 v2** quantitative calculation API settling USDC on Base Mainnet (`eip155:8453`).

- **No API keys or accounts required:** Pay per call with USDC over HTTP `402`.
- **Validate before charging (`\$0`):** Request size (`> 64 KiB` → `413`), non-finite JSON, and schema validation (`422`) execute strictly *before* payment verification.
- **Caller-supplied inputs only:** Zero brokerage connections and zero redistribution of third-party market data feeds.

> **Disclaimer:** Pure-compute quantitative calculation utility only; not financial or investment advice. Provided AS-IS without warranty. See [Terms of Use](https://quant-x402-api.fly.dev/terms).

---

## Endpoints & Pricing

**Base URL:** `https://quant-x402-api.fly.dev` · **Network:** Base Mainnet (`eip155:8453`) · **Asset:** USDC (`0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913`)

### Paid Endpoints (`x402` v2 `exact`)

| Method & Path | Price (USDC) | Atomic Units (6 dec) | Description |
| :--- | :---: | :---: | :--- |
| `POST /v1/options/plan-success` | `$0.01` | `10000` | Options probability & EV simulator (Black-Scholes antithetic Monte Carlo with Brownian-bridge intraday barriers) |
| `POST /v1/options/stress-test` | `$0.005` | `5000` | Multi-position portfolio stress test (up to 50 positions) with conservative delta/gamma MtM, intrinsic loss floors, and equity-floor distances |
| `POST /v1/regime/volatility-macro` | `$0.005` | `5000` | VIX term-structure regime (`VIX9D`/`VIX`/`VIX3M`, 252d percentile), prediction-market Shannon entropy, and Treasury yield-curve spreads |

### Free Discovery & Documentation

| Endpoint | Purpose |
| :--- | :--- |
| [`GET /`](https://quant-x402-api.fly.dev/) | Machine- and human-readable overview with canonical links |
| [`GET /health`](https://quant-x402-api.fly.dev/health) | Service status, active network, and USDC contract address |
| [`GET /catalog`](https://quant-x402-api.fly.dev/catalog) | Full standalone Draft 2020-12 JSON schemas, examples, and prices |
| [`GET /docs`](https://quant-x402-api.fly.dev/docs) | Interactive OpenAPI / Swagger UI |
| [`GET /llms.txt`](https://quant-x402-api.fly.dev/llms.txt) | Concise index for AI crawlers and agents |
| [`GET /SKILL.md`](https://quant-x402-api.fly.dev/SKILL.md) | Live Agent Skill served directly over HTTPS |
| [`GET /terms`](https://quant-x402-api.fly.dev/terms) | Plain-text Terms of Use (`AS-IS`, model limits, liability cap) |

---

## Quickstarts

### 1. `curl` — Free Validation & `402` Challenge

```bash
# Free discovery
curl -s https://quant-x402-api.fly.dev/health | jq

# Free 422 validation (costs $0)
curl -i -X POST https://quant-x402-api.fly.dev/v1/options/plan-success \
  -H "Content-Type: application/json" \
  -d '{"invalid": true}'

# Fetch x402 v2 payment challenge (HTTP 402 + PAYMENT-REQUIRED header)
curl -i -X POST https://quant-x402-api.fly.dev/v1/options/plan-success \
  -H "Content-Type: application/json" \
  -d @examples/payloads/plan_success.json
```

### 2. Python (`examples/client.py`)

Requires Python `3.12+` and `httpx` (`pip install httpx` or `uv run --with httpx ...`):

```bash
# Run free live checks (/, /health, /catalog, 422, and all three 402 headers)
uv run --with httpx python examples/client.py --check

# Execute a paid call via Coinbase CLI (optional; spends exact route fee in USDC)
uv run --with httpx python examples/client.py \
  --pay \
  --route plan-success \
  --portfolio-id <your-coinbase-portfolio-id>
```

### 3. Node.js 20+ (`examples/client.mjs`, zero dependencies)

```bash
node examples/client.mjs
```

### 4. Use as an AI Agent Skill

Copy [`SKILL.md`](SKILL.md) into your agent's skills directory, or point your agent directly at:

```text
https://quant-x402-api.fly.dev/SKILL.md
```

---

## License

MIT — see [`LICENSE`](LICENSE). (API service terms live at [https://quant-x402-api.fly.dev/terms](https://quant-x402-api.fly.dev/terms).)
