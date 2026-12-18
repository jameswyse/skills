# Over-fix patterns

Findings that past reviews fixed and shouldn't have, most frequent first. Each sounded serious alone,
was reproduced with a constructed input, and had a fix that looked small. Each fix added production
logic for a trigger the system doesn't have. A reviewer reports a finding that matches one of these
only with evidence that its trigger occurs in this system. Step 3 rejects such a finding, or
accepts its risk, unless it passes the fix gate. A review bot's comment gets the same answer.

- **Input nobody produces.** A guard for a value that the producing code never emits or a boundary
  already refuses, such as a slug made of only its prefix when the generator always appends an ID,
  a response shape the system's own server never sends, or a request sequence the load balancer
  never forwards. A refactor or library replacement that must keep behaviour identical owes that
  for the inputs the system receives, not for `NaN` in a config file, an option no deployed config
  sets, a fraction in a flag the schedules pass as a whole number, emoji in a short label, or a
  case the replaced tool didn't handle either. Read the deployed configs and scheduled commands
  before restoring what a refactor removed.
- **Developer tooling held to product standards.** A lint rule, codemod, build script, or test
  helper misses code that a developer would have to write on purpose, such as a stray file outside
  the checked paths, or an options object that is spread or mutated before use. The person who hits
  the gap is the one who wrote the code, and the cost is a missed warning.
- **Syntax nobody writes.** Static analysis doesn't follow a form that no file in the repository
  uses, such as a `satisfies` wrapper, a parenthesised entry around an array of literals, or a
  fallback array in a `package.json` import map. Whoever first writes that form sees the result at
  once.
- **An environment nobody runs.** A fallback, cache, or branch for a runtime, time zone, locale, or
  configuration that no deployment or supported machine has, such as `TZ=Etc/Unknown`.
- **A seam for a test.** A parameter, option, or injection point added to production code so that a
  test can reach or observe a path, such as a logger option that only the test passes. Use an
  existing seam, or leave the path untested.
- **A coincidence that shows itself and passes.** Two trusted users acting in the same instant, a
  second click before the first response, or a component that unmounts while a chunk loads, where
  the result is an error or a stale view that the next action clears.
- **A fix for a fix.** A finding against code an earlier round's fix added, such as connection
  tracking that each round extends to cover what the last round's code made possible. See
  [Fix rounds](fix-rounds.md).

None of these excuses a finding that an untrusted party can trigger on purpose, or one that silently
loses, corrupts, or exposes stored data, however unlikely the trigger is by accident.

Update this list from calibration as [Calibration](calibration.md) describes.
