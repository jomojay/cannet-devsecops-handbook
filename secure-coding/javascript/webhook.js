// A01 SSRF: partner webhook registration (handbook chapter 06, CanNet Open API).
// No third-party dependencies: uses Node's built-in net.BlockList.
import { lookup } from "node:dns/promises";
import { BlockList, isIP } from "node:net";

const blocked = new BlockList();
for (const [net, bits] of [
  ["0.0.0.0", 8], ["10.0.0.0", 8], ["100.64.0.0", 10], ["127.0.0.0", 8],
  ["169.254.0.0", 16], ["172.16.0.0", 12], ["192.168.0.0", 16], ["224.0.0.0", 4],
]) blocked.addSubnet(net, bits, "ipv4");
for (const [net, bits] of [["::1", 128], ["fc00::", 7], ["fe80::", 10]]) blocked.addSubnet(net, bits, "ipv6");

export function isWebhookAllowedVulnerable(rawUrl) {
  // VULNERABLE: only checks that it parses as a URL
  new URL(rawUrl);
  return true;
}

export async function assertSafeWebhook(rawUrl, resolve = lookup) {
  // FIXED: HTTPS only, resolve the name, refuse private, loopback, link-local and metadata ranges
  const url = new URL(rawUrl);
  if (url.protocol !== "https:") throw new Error("Webhook must use HTTPS");
  const host = url.hostname.replace(/^\[|\]$/g, "");
  const address = isIP(host) ? host : (await resolve(host)).address;
  const family = isIP(address) === 6 ? "ipv6" : "ipv4";
  if (blocked.check(address, family)) throw new Error("Webhook host not allowed");
  return url;
}
