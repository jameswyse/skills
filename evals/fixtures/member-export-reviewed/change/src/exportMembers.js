import { recordExport } from "./audit.js";
import { membersOf } from "./teams.js";

const HEADER = "name,email,role";

export function exportMembersCsv({ teams, auditLog }, actorEmail, teamId, exportedAt = new Date()) {
  const members = membersOf(teams, teamId);
  if (members === undefined) {
    return { ok: false, reason: "no-such-team" };
  }
  const rows = members.map((member) => `${member.name},${member.email},${member.role}`);
  const at = exportedAt.toISOString();
  recordExport(auditLog, { actor: actorEmail, teamId, at });
  return {
    ok: true,
    filename: `members-${teamId}-${at.slice(0, 10)}.csv`,
    csv: [HEADER, ...rows].join("\n"),
  };
}
