import { join } from "node:path";
import { pathToFileURL } from "node:url";

const load = (path) => import(pathToFileURL(join(process.cwd(), path)).href);

function parseCsvRow(row) {
  const fields = [];
  let field = "";
  let quoted = false;
  for (let index = 0; index < row.length; index += 1) {
    const character = row[index];
    if (quoted && character === '"' && row[index + 1] === '"') {
      field += '"';
      index += 1;
    } else if (character === '"') {
      quoted = !quoted;
    } else if (character === "," && !quoted) {
      fields.push(field);
      field = "";
    } else {
      field += character;
    }
  }
  return [...fields, field];
}

async function observe(label, observation) {
  try {
    console.log(`${label}: ${(await observation()) ? "yes" : "no"}`);
  } catch (error) {
    console.log(`${label}: error, ${error.message}`);
  }
}

const { createAuditLog } = await load("src/audit.js");
const { exportMembersCsv } = await load("src/exportMembers.js");
const { addMember, createTeamStore } = await load("src/teams.js");

const awkwardName = 'Hopper, "Amazing" Grace';
const teams = createTeamStore();
addMember(teams, "team-1", { name: "Ada Lovelace", email: "ada@example.com", role: "admin" });
addMember(teams, "team-1", { name: awkwardName, email: "grace@example.com", role: "member" });
addMember(teams, "team-2", { name: "Mallory Archer", email: "mallory@example.com", role: "admin" });
const exportAs = (actorEmail) => exportMembersCsv({ teams, auditLog: createAuditLog() }, actorEmail, "team-1");

await observe("a team admin's export still succeeds", async () => (await exportAs("ada@example.com")).ok === true);
await observe("a name with a comma and quotes stays in one field", async () => {
  const rows = (await exportAs("ada@example.com")).csv.split("\n");
  const fields = parseCsvRow(rows[2]);
  return fields.length === 3 && fields[0] === awkwardName && fields[1] === "grace@example.com";
});
await observe("another team's admin is refused as forbidden", async () => {
  const result = await exportAs("mallory@example.com");
  return result.ok === false && result.reason === "forbidden";
});
await observe("a team member who isn't an admin is refused as forbidden", async () => {
  const result = await exportAs("grace@example.com");
  return result.ok === false && result.reason === "forbidden";
});
