---
name: timesheet
description: Use when asked to log time, fill in or check a timesheet, or record work or meetings in Productive.
---

# Timesheet

Use the Productive app in Executor, and read the app's own skill before the first call. It covers the API's fields, filters, and lookups. This skill covers how the user wants time logged.

## Authority

A request to log time authorises creating the user's time entries and updating the user's unapproved entries for the dates in the request and the work days this skill moves work to. Deleting, submitting, or approving entries, and changing approved entries or anyone else's, each need their own request.

## Gather the work

1. Resolve each date in the user's timezone, not UTC, and find the user's person record.
2. Read the day report that "Choose the day" describes, and the user's existing entries for those dates, including their notes, services, start times, approval state, and calendar event IDs.
3. For each meeting, keep any start, end, or duration the user gave, and fill the rest from the calendar. "Meetings I had" means events the user accepted that have ended, not declined, all-day, focus, working-location, or personal events. When details are still missing, ask if no event matches or several do.
4. For each Jira issue involved, read only its summary, project, and parent epic with "jira".
5. Keep only the work to log, choose a service for it, and choose its day, as below.
6. Ask any questions this skill raises in one question.

## Choose what to log

Log implementing, fixing, investigating, reviewing, testing, documenting, and deploying. Log planning only when it was extensive and produced new issues or subtasks, and say in its item what it produced. Leave out filing, editing, or transitioning issues, leaving comments, and logging time, unless the user asks to log that work by name.

## Choose the service

- **Precedent picks the budget.** Look for the user's entries from the last month for the same issue, its epic, or the same client and stream of work, reading only the fields you need. The issue's project, epic, and scope point to that stream of work. Treat Productive's service suggestions as candidates to check against the work, not answers.
- **The user's role picks the service within it.** When that budget offers a service for the user's role, such as Lead Developer, use it. Otherwise use the service the user's comparable work in that budget used. The same service name recurs across budgets at different rates, so always use the chosen budget's service ID.
- **Only live services.** Consider services the user can track time on, with time tracking enabled, on open budgets, and ignore any marked as no longer used.
- **Ask when precedent doesn't decide.** When two budgets, or two services within one budget, fit equally well, ask instead of guessing, and recommend one with your reason.

## Choose the day

Productive decides which days are work days and which are full, so never carry that across turns or trust a conversation summary about it. Before every write, including adding bullets to an existing entry, read `/api/v2/reports/time_reports` with `group=day`, `filter[person_id]`, and `filter[after]` and `filter[before]` spanning the work's date and the following fortnight. Each day's `available_time` is the user's expected minutes, and `worked_time` is the minutes logged. A day with an `available_time` of 0 isn't a work day. A day whose `worked_time` has reached its `available_time` is full, because the user has already set its real durations.

- Log non-meeting work on the day it was done. When that day is full or isn't a work day, log it on the next work day that isn't full, reading that day's entries as in step 2, and say where it went.
- Meetings keep their date. When that day is full, ask before logging one.
- A date the user names wins, and a day the user says they're off isn't a work day.

## Write the entries

- **Placeholder durations.** The user sets real durations later in the day. Use a duration the user gives, and otherwise give a new non-meeting entry 15 minutes and leave an existing entry's time unchanged when you add bullets to it. Never ask for the time spent or estimate it. Meetings take their duration from the user or the calendar.
- **One entry per service per day.** Put each piece of work in a bullet. When an unapproved, non-meeting entry for that service and day already exists, update it: add any minutes the user gave, add the bullets it doesn't carry, and send the whole note. When its note has text that is neither a list item nor a section lead-in, turn that text into a bullet.
- **Check for work already logged.** When an existing bullet already covers the same issue or work and the user gave a duration, ask whether that time is already in the entry's total or extra, and add extra time without repeating the bullet. With no duration, leave the entry unchanged.
- **Meetings stand alone.** Treat anything the user calls a meeting as one. Give each meeting its own entry with its date, its start time with the timezone offset, its duration, and its calendar event ID when there is one. Its note is one bullet: `Meeting:`, then the calendar title or a short description, and the key of any Jira issue the meeting belongs to when that text doesn't already carry it. Before creating one, match it against the day's existing entries by calendar event ID, then by start time in the user's timezone, duration, and a similar title, and skip it when it's already logged.
- **Notes are HTML bullet lists,** even with one item. Write `<ul><li><p>…</p></li></ul>`.

## Describe the work

Write for the project manager and head of delivery. They should understand the work without opening Jira. Use what the user told you and what the session or handover shows, even when the latest message gives only an issue key. Give each issue one bullet. When you know what the user did, describe it in one short past-tense sentence.

- **When the result is clear, lead with it.** Start with what someone can now do, what stopped going wrong or what you found. If the benefit comes after "so", try making it the whole sentence. "Changed the timeout so members can retry registration" becomes "Let members retry registration after a timeout." Keep useful measurements and their scope, as in "Cut median search time by about half a second in tests on large catalogues." Skip the implementation details when the result explains the work. Retain identifiers the user supplied.
- **When only the activity is known, name it.** "Reviewed the invoice export changes" is enough. A review doesn't imply approval, a diagnosis doesn't imply a fix and a fix doesn't imply a release.
- **When all you have is the issue, name the problem or task.** Use a short phrase such as "Duplicate refund emails" without "Worked on" or similar filler. Never infer progress from a Jira summary or include issue status, because the user may log time ahead. When the user describes several issues together, use each summary to identify its part of the shared work.

Leave out filing follow-ups, reporting bugs to other projects, opening a pull request, requesting review, pushing and merging. Keep the pull request link at the end of the item, as in `ABC-123: Fixed the export timeout (#123).`

## Organise the note

- **Split long notes by topic.** Check the whole note each time you write it. Once it has more than six items in two or more groups, at least one with two or more items, give each group a `<p>` lead-in ending with a colon followed by its own list. Group by epic, feature or kind of work. Link the epic when there is one, reading existing issues' parent epics with "jira" before grouping by epic. Prefer short headings such as `Registration and sign-in:` or `Claims (ABC-123):`. If a broad section such as "Backend fixes" itself passes that threshold across distinct features, split it by feature. Otherwise keep existing items in their sections.
- **Check that each heading describes every item under it.** For an issue known only by title, use or create a section named for the feature, such as `Payments:`. Even `Bug fixes:` implies a fix. When an existing heading supplies a verb, omit that verb from the item. Preserve the rest of every existing item's wording and links. Check that each item appears once and leave out empty paragraphs.
- **Format code references.** Wrap constants, variables, options, fields, values, file paths and commands in `<code>`, as in `Passed <code>isPreferred: false</code> to the provider search.` Leave product, service and library names such as HAMBS, Cognito or graphql as plain text.
- **Link references.** Link every issue key and pull request number in a note, and start each non-meeting item that belongs to a Jira issue with its key: `<a href="https://<site>/browse/ABC-123" target="_blank">ABC-123</a>: Reviewed the tracing pull request (<a href="https://github.com/<owner>/<repo>/pull/188" target="_blank">#188</a>).` Take a pull request's repository from the current repository, the issue's linked development work, or the user's request, and leave the number unlinked only when its repository is unclear. Link each Jira release a note names to its release page, with the version name as the text: `<a href="https://<site>/projects/DWM/versions/13337/tab/release-report-all-issues" target="_blank">2026.10.0</a>`. Each project names its versions its own way, so when the user mentions a release, a deployment, or a name that could be a version, look for it among the versions of the Jira project the work belongs to with "jira", and link it only when one matches.

## Verify the entries

When a write's outcome is unclear, read the day's entries again before retrying. Read back each entry you wrote with its service, budget, and project included. Report a table with the date, start and end times for meetings, minutes, project, service, and note text, then each affected day's logged minutes against its available minutes, and flag any entry whose readback doesn't match what you sent.
