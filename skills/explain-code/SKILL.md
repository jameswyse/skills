---
name: explain-code
description: Use when explaining code or a code change, answering a question about how code works, or when asked for a diagram or visual of code.
license: MIT
---

Before answering how code behaves, read the code that decides the answer, following the path across module, service, and repository boundaries until you reach it. When part of the answer rests on a schema, name, type, or documentation instead of code you read, say which part and where the trace stopped.

Use a visual when the user requests one or it clarifies code structure, flow, or a change. For a simple fact, lookup, or change best explained in a sentence, answer in prose and stop. Loading this skill does not require a diagram or HTML file.

When a visual helps, skip the preamble and pick the smallest view that makes the key point clear. Choose the view by the shape the reader has to follow:

- Show steps inside one function, where order, loops, or early returns are the point, as pseudocode:

```text
on(save)
  if content is unchanged
    return cached result
  write new content
  return fresh result
```

- Show which function calls which as a call tree:

```text
submitForm
  createSession
    persistPrompt
    launchAgent
  navigateToSession
```

- Show UI structure as a component tree, including state and module boundaries that matter:

```tsx
<SessionPage> (apps/example/src/routes/session.tsx)
  useSessionEvents()
  <SessionToolbar>
    <RunSkillButton> (packages/ui)
```

- Show file responsibility or a broad refactor as a shallow file tree:

```text
src/
├── commands/       # parses user actions
├── sessions/       # owns session state
└── transport/      # sends API requests
```

- Show branches that end in different outcomes, such as responses, states, or error paths, as a Mermaid flowchart. A text block that points at outcomes with `->` or lines them up in columns is a flowchart drawn by hand, so draw it in Mermaid:

```mermaid
flowchart TD
    Webhook --> Signature{signature valid?}
    Signature -->|no| Reject["401"]
    Signature -->|yes| Seen{event already handled?}
    Seen -->|yes| Ignore["200, no work"]
    Seen -->|no| Handle[handle event] --> Done["200"]
```

- Show messages between components or services over time as a Mermaid sequence diagram:

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant Daemon
    User->>UI: choose command
    UI->>Daemon: send expanded prompt
    Daemon-->>UI: stream result
```

- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

For a file-layout change:

```diff
 src/
 ├── commands/
+│   └── explain.ts       # expands the slash command
 ├── sessions/
-└── transport.ts
+└── transport/
+    ├── client.ts
+    └── stream.ts
```

For a call-tree or call-stack change:

```diff
 submitForm
   createSession
     persistPrompt
+    expandSkillMention
     launchAgent
-  navigateToSession
+  navigateToSession
+    subscribeToEvents
```

For a state or control-flow change:

```diff
 on(save)
-  write content
+  if content is unchanged
+    return cached result
+  write new content
+  invalidate cache
```

- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape:

```ts
function expandSkill(command: string): string {
  const skillName = command.slice(1)
  return `use the ${skillName} skill`
}
```

- For a visual UI, layout, state comparison, or concept too dense for Mermaid, write one focused HTML file, a diagram, an infographic, or a short slide deck, whichever fits the point. Match the product's colors, type, spacing, and components; use real labels and data; support desktop and mobile. Write it to `<tmpdir>/explain-code-{description}.html` and check it once with `html_preview` at `390` pixels wide when that tool is available, then deliver it as the "html-report" skill describes: inline or attached in T3 Code, otherwise as its absolute path. Never open it in a browser, because I read from another machine.

### guidance

Place each visual next to the short text it supports. Keep each line of a text view short enough to read without wrapping or scrolling. When a line needs a list of cases or a trailing note, move that detail into bullets under the view, or switch to the view that matches its shape. Quote a Mermaid label that contains parentheses, brackets, or quotes, such as `Reject["401 (was 500)"]`, because Mermaid fails to parse it unquoted. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.
