import { test } from "node:test";
import assert from "node:assert/strict";
import { isWebhookAllowedVulnerable, assertSafeWebhook } from "../webhook.js";
import { decideVulnerable, decideFixed } from "../fraud.js";

const metadata = "https://169.254.169.254/metadata/identity/oauth2/token";

test("SSRF: vulnerable check accepts the cloud metadata address", () => {
  assert.equal(isWebhookAllowedVulnerable(metadata), true);
});

test("SSRF: fixed check rejects metadata, private and plain HTTP targets", async () => {
  await assert.rejects(assertSafeWebhook(metadata), /not allowed/);
  await assert.rejects(assertSafeWebhook("https://10.20.0.5/hook"), /not allowed/);
  await assert.rejects(assertSafeWebhook("http://partner.example/hook"), /HTTPS/);
  // A public name that resolves to an internal address is also refused
  const evilDns = async () => ({ address: "10.20.0.5" });
  await assert.rejects(assertSafeWebhook("https://rebind.example/hook", evilDns), /not allowed/);
});

test("SSRF: fixed check accepts a public partner", async () => {
  const publicDns = async () => ({ address: "102.89.0.10" });
  const url = await assertSafeWebhook("https://hooks.partner.example/cannet", publicDns);
  assert.equal(url.hostname, "hooks.partner.example");
});

const brokenFraudService = { score: async () => { throw new Error("timeout"); } };

test("Fail closed: vulnerable code approves when the fraud service is down", async () => {
  assert.equal(await decideVulnerable({ ref: "T1" }, brokenFraudService), "approve");
});

test("Fail closed: fixed code holds when the fraud service is down", async () => {
  assert.equal(await decideFixed({ ref: "T1" }, brokenFraudService), "hold");
});
