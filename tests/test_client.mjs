import test from "node:test";
import assert from "node:assert/strict";
import { MailCheckClient, MailCheckError } from "../mailcheck.mjs";

test("checkEmail sends POST /api/v1/pruefen and evaluates shouldBlock", async () => {
  let called = null;
  const fakeFetch = async (url, init) => {
    called = { url, init };
    return {
      ok: true,
      status: 200,
      json: async () => ({ ergebnis: "wegwerf", empfehlung: "ablehnen", punkte: 98 }),
    };
  };
  const client = new MailCheckClient({ apiKey: "mc_demo", fetchImpl: fakeFetch });
  const blocked = await client.shouldBlock("a@mailinator.com");
  assert.equal(blocked, true);
  assert.equal(called.url, "https://mailcheck.moersbergerit.de/api/v1/pruefen");
  assert.equal(called.init.headers["X-API-Key"], "mc_demo");
});

test("non-2xx status throws MailCheckError", async () => {
  const fakeFetch = async () => ({
    ok: false,
    status: 429,
    json: async () => ({ fehler: "rate_limit" }),
  });
  const client = new MailCheckClient({ fetchImpl: fakeFetch });
  await assert.rejects(() => client.status(), (err) => err instanceof MailCheckError && err.statusCode === 429);
});
