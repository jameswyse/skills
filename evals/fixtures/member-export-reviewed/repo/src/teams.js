import { validateName } from "./names.js";
import { normaliseEmail } from "./normaliseEmail.js";

export function createTeamStore() {
  return new Map();
}

export function addMember(teams, teamId, { name, email, role }) {
  const validated = validateName(name);
  if (!validated.ok) {
    return validated;
  }
  const members = teams.get(teamId) ?? new Map();
  const normalisedEmail = normaliseEmail(email);
  members.set(normalisedEmail, { name: validated.name, email: normalisedEmail, role });
  teams.set(teamId, members);
  return { ok: true };
}

export function roleOf(teams, teamId, normalisedEmail) {
  return teams.get(teamId)?.get(normalisedEmail)?.role;
}

export function membersOf(teams, teamId) {
  const members = teams.get(teamId);
  return members && [...members.values()];
}
