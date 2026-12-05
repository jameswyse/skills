# Member export

A team admin downloads the team's member list as a CSV file.

## Requirements

1. A team that doesn't exist returns `no-such-team`, whoever asks.
2. Only an admin of the team may export it. Anyone else gets `forbidden`.
3. The CSV has the header `name,email,role` and one row per member, in the order they joined.
4. The file is named `members-<teamId>-<YYYY-MM-DD>.csv`, using the date of the export.
5. Each successful export adds an audit entry with the actor, the team and the time.
