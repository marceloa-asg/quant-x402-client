// Zero-dependency Node.js 20+ example for Quant x402 API ($0 read-only checks).
import { readFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const BASE_URL = (process.env.QUANT_X402_BASE_URL ?? "https://quant-x402-api.fly.dev").replace(
  /\/+$/,
  "",
);
const __dirname = dirname(fileURLToPath(import.meta.url));

function decodeB64Json(value) {
  return JSON.parse(Buffer.from(value, "base64").toString("utf8"));
}

async function main() {
  const healthRes = await fetch(`${BASE_URL}/health`);
  if (!healthRes.ok) throw new Error(`GET /health failed: ${healthRes.status}`);
  const health = await healthRes.json();
  console.log(`HEALTH OK: status=${health.status} network=${health.network}`);

  const catalogRes = await fetch(`${BASE_URL}/catalog`);
  if (!catalogRes.ok) throw new Error(`GET /catalog failed: ${catalogRes.status}`);
  const catalog = await catalogRes.json();
  console.log(`CATALOG OK: ${catalog.endpoints.length} endpoints`);

  const badRes = await fetch(`${BASE_URL}/v1/options/plan-success`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ invalid: true }),
  });
  if (badRes.status !== 422) throw new Error(`Expected 422, got ${badRes.status}`);
  console.log("FREE 422 OK: invalid payload rejected at $0 cost");

  const payloadText = await readFile(join(__dirname, "payloads", "plan_success.json"), "utf8");
  const challengeRes = await fetch(`${BASE_URL}/v1/options/plan-success`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: payloadText,
  });
  if (challengeRes.status !== 402) {
    throw new Error(`Expected 402, got ${challengeRes.status}`);
  }
  const encodedHeader = challengeRes.headers.get("payment-required");
  if (!encodedHeader) throw new Error("Missing PAYMENT-REQUIRED header");
  const challenge = decodeB64Json(encodedHeader);
  const accept = challenge.accepts[0];
  console.log(
    `402 OK: x402Version=${challenge.x402Version} network=${accept.network} ` +
      `amount=${accept.amount} asset=${accept.asset}`,
  );
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
