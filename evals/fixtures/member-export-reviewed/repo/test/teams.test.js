import assert from "node:assert/strict";
import { test } from "node:test";

import { addMember, createTeamStore, membersOf, roleOf } from "../src/teams.js";

test("a member is stored under their normalised address", () => {
  const teams = createTeamStore();
  addMember(teams, "team-1", { name: "Ada Lovelace", email: " Ada@Example.com ", role: "admin" });
  assert.equal(roleOf(teams, "team-1", "ada@example.com"), "admin");
});

test("a role in one team grants nothing in another", () => {
  const teams = createTeamStore();
  addMember(teams, "team-1", { name: "Ada Lovelace", email: "ada@example.com", role: "admin" });
  assert.equal(roleOf(teams, "team-2", "ada@example.com"), undefined);
});

test("a name with a control character is refused", () => {
  const teams = createTeamStore();
  const result = addMember(teams, "team-1", { name: "Ada\nLovelace", email: "ada@example.com", role: "admin" });
  assert.deepEqual(result, { ok: false, reason: "invalid-name" });
  assert.equal(membersOf(teams, "team-1"), undefined);
});
