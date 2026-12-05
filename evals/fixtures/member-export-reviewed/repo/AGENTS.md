# AGENTS

- Run `npm test` before finishing.
- Use named exports.
- Return a failure the caller must handle as `{ ok: false, reason }`. Throw only for programmer errors.

## Operating context

- Customers' team admins reach these functions through the web app's API. Every caller is a signed-in user, and one customer must never see another customer's data.
- The web app generates each team ID as `team-` followed by digits. The API layer passes the ID from the route as a string, and the signed-in user's email exactly as `addMember` stored it.
- `addMember` is the only way a member enters a team, and nothing removes one.
- The API layer calls `exportMembersCsv` without a date, and builds the `Content-Disposition` header from `filename`. Nothing writes the export to disk.
