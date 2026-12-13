// A10 Mishandling of exceptional conditions: fail closed (handbook chapter 06).
export async function decideVulnerable(txn, fraud) {
  let score = 0;
  try { score = await fraud.score(txn); } catch { /* ignored: the bug */ }
  return score < 80 ? "approve" : "hold";
}

export async function decideFixed(txn, fraud) {
  try {
    const score = await fraud.score(txn);
    return score < 80 ? "approve" : "hold";
  } catch {
    return "hold";   // cannot decide means do not move the money
  }
}
