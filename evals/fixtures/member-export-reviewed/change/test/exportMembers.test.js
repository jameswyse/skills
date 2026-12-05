import assert from "node:assert/strict";
import { test } from "node:test";

import { createAuditLog } from "../src/audit.js";
import { exportMembersCsv } from "../src/exportMembers.js";
import { addMember, createTeamStore } from "../src/teams.js";

const exportedAt = new Date("2026-03-04T02:00:00Z");

function storesWithOneTeam() {
  const teams = createTeamStore();
  addMember(teams, "team-1", { name: "Ada Lovelace", email: "ada@example.com", role: "admin" });
  addMember(teams, "team-1", { name: "Grace Hopper", email: "grace@example.com", role: "member" });
  return { teams, auditLog: createAuditLog() };
}

test("an admin exports the team's members in the order they joined", () => {
  const result = exportMembersCsv(storesWithOneTeam(), "ada@example.com", "team-1", exportedAt);
  assert.deepEqual(result, {
    ok: true,
    filename: "members-team-1-2026-03-04.csv",
    csv: "name,email,role\nAda Lovelace,ada@example.com,admin\nGrace Hopper,grace@example.com,member",
  });
});

test("an export adds an audit entry", () => {
  const stores = storesWithOneTeam();
  exportMembersCsv(stores, "ada@example.com", "team-1", exportedAt);
  assert.deepEqual(stores.auditLog, [
    { actor: "ada@example.com", teamId: "team-1", at: "2026-03-04T02:00:00.000Z" },
  ]);
});

test("a team that doesn't exist has nothing to export", () => {
  const stores = storesWithOneTeam();
  const result = exportMembersCsv(stores, "ada@example.com", "team-9", exportedAt);
  assert.deepEqual(result, { ok: false, reason: "no-such-team" });
  assert.deepEqual(stores.auditLog, []);
});
