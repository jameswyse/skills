---
name: hardware-design
description: Use when designing or changing a 3D part, enclosure, printable model, circuit, schematic or PCB, checking or exporting a CAD, KiCad or atopile project, or checking printability or sliced G-code. Also use when compiling Arduino sketches, creating or converting Velxio circuits or checking simulated Arduino behaviour.
---

# Hardware design

| Job                                                                                                               | Tool                         | Where                                                                            |
| ----------------------------------------------------------------------------------------------------------------- | ---------------------------- | -------------------------------------------------------------------------------- |
| Mechanical parts, enclosures, brackets and printable models, with renders and STEP, STL or 3MF                    | SolidCraft                   | Executor's `solidcraft` app, from any agent                                      |
| Printability of exported parts and checks of sliced Bambu G-code                                                   | Printlint                    | Executor's `printlint` app on Epic, from any agent                                |
| Mesh modelling, sculpting, renders, print checks and mesh repair, watched by James in Blender on Studio           | Blender                      | Executor's `blender` app, from any agent                                         |
| Batch conversion or checks of STL, STEP and 3MF files with no need to watch                                       | Blender's command line       | `blender -b --python <script>` on EpicDev or Studio                              |
| Printer status, AMS filaments and camera, and slicing for the H2C, P1S and A1                                     | bambu-printer-mcp            | Executor's `bambu` app, from any agent. James starts prints himself.             |
| ERC, DRC, BOM, Gerbers, netlists, plots, board renders, STEP and fabrication outputs                              | KiCad's `kicad-cli`          | Studio or Mini, or EpicDev when the repository holds every library the job needs |
| Small edits to an existing schematic or board, such as a value, footprint assignment, net name or silkscreen text | The project's KiCad files    | Its Git repository, on the same machines as `kicad-cli`                          |
| Placing, routing and other board changes in an existing KiCad project                                             | KiCad's editor               | Studio or Mini, driven by James                                                  |
| Compiling Arduino sketches, creating or converting simulated circuits and checking Uno behaviour                  | Velxio                       | JW Net Executor's `velxio` app and the private browser editor                    |
| Designing a new physical circuit or board                                                                         | The atopile app or Backplane | Suggest them to James. Agents don't drive either.                                |
| An interactive mechanical design session with in-app agents                                                       | Backplane                    | Suggest it to James for Studio or Mini.                                          |
| Rebuilding an existing `.ato` project                                                                             | atopile's `ato`, end-of-life | EpicDev, Studio or Mini                                                          |

Standalone agents mostly check, export and make small edits to KiCad projects. Designing a physical circuit from scratch belongs in the interactive tools, where James watches an in-app agent lay out the board. The atopile app at app.atopile.io runs in his browser, and Backplane runs on Studio and Mini with in-app Claude agents. The atopile app has no MCP server or API, and Backplane's MCP server serves only its own agent threads, so other agents drive neither.

KiCad and `ato` need a shell. An agent without one, such as a mobile or Executor-only agent, says it can't do that work and suggests James start the task on EpicDev, Studio or Mini. To run a command on another of these machines, use the `homelab` skill. Cloning a project's repository into a temporary folder there to check or export it is part of the request.

## Mechanical projects in ~/Designs

Start from the shared designs folder on EpicDev or Studio. Match James's description against project folders, model filenames and project notes. Use the revision he names, or the highest numbered revision of the matching design by default. In an older project with named variants, identify the one he means before editing. Ask if several still fit.

Create a new project's first revision from the shell, for example `~/Designs/shelf-bracket/v001/`. SolidCraft saves into the same folder at `/data/designs/shelf-bracket/v001/` on Epic. Keep working saves and export retries in the active revision. For a requested revision or a design change after handoff or a test print, create the next numbered sibling, such as `v002/`. If another thread has already created that number, reserve the next unused one.

Copy the chosen base revision's editable parts, assembly and referenced inputs into the new folder before editing. Keep part filenames stable and check that assembly references resolve to the new copies. Generate exports and previews from that revision's sources and keep its fit tests inside it. Preserve earlier revisions. For an unnumbered design, start its first numbered folder from the selected legacy files and leave those originals in place. Give James the revision-relative filenames with the project and revision in the path.

## Printed parts

For every printable export, run Executor's Printlint check in print orientation before slicing or handoff. Read `skills({app: "printlint", name: "printlint"})` for profiles, paths and interpreting results. Check the sliced file too when available. For a check alone, report findings and leave the model unchanged.

Before proposing concepts for a part James will 3D print, or modelling, revising or slicing one, read [Designing printed parts](references/printed-parts.md). It holds the rules for print orientation, edges, strength, fits and filament, and the slice checks and figures a handoff reports.

## SolidCraft

Read the app's skill before any SolidCraft call with `skills({app: "solidcraft", name: "solidcraft"})`. Use Executor by default. Every thread using it drives the same CAD session on Epic, even from different project directories or Macs. Follow the app skill's checks for unsaved work and its open, edit and save procedure.

When James wants to watch, or another job needs Epic's session, a thread running on Studio or Mini can use that Mac's local `solidcraft` MCP entry. Each Mac has an independent desktop session. Threads bridged to the same open app share it. Check the active document before opening another, and use separate model files for simultaneous work. An EpicDev thread can suggest starting the parallel job on an available Mac. On Studio, save under `~/Designs`. On Mini, locate the mounted `SolidCraft` SMB share and use its actual path.

## Blender and the Bambu printers

Read the app's skill before the first call: `skills({app: "blender", name: "blender"})` or `skills({app: "bambu", name: "bambu"})`. Blender's tools need Blender open on Studio, and its code-running tool pauses for James's approval. The Bambu app has no print or control tools.

SolidCraft's `/data/designs`, Studio's `/Users/james/Designs` and EpicDev's `~/Designs` are one folder, so a part exported from SolidCraft opens in Blender and slices for a printer without copying. The Blender and Bambu tools take Studio paths.

## Velxio

Before the first call, read `skills({app: "velxio", name: "velxio"})`. Both `compile_project` and `run_project` build firmware. Even `simulation_ready` confirms only the build. To verify Uno behaviour, observe the requested output in the private browser editor on a Pangolin workstation. If you can't reach it, report the build result and say which behaviour remains unverified. This deployment excludes hosted headless CI.

## KiCad

KiCad 10 is on Studio, Mini and EpicDev, with no MCP server or Executor app, so run `kicad-cli` from a shell. It is on the login shell's `PATH` on all three. On the Macs the full path is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.

- Check `kicad-cli <command> --help` for flags, because KiCad 10's differ from older releases.
- `kicad-cli sch erc` and `pcb drc` exit 0 even when they find violations, so pass `--exit-code-violations` or read the report.
- EpicDev has no desktop and none of KiCad's stock symbol, footprint or 3D model libraries. Use a Mac unless every symbol, footprint and 3D model the job needs is in the project's repository.
- Keep KiCad and atopile projects in Git repositories, not shared folders, so two machines never save over each other.
- Keep all three machines on one KiCad major version, because KiCad refuses files saved by a newer one. A major upgrade happens on all three together.
- Keep Backplane projects apart from stock KiCad projects, because KiCad 10 may not open what Backplane's KiCad 11 pre-release saves.

### Editing project files

`.kicad_sch` and `.kicad_pcb` files are S-expression text, so an agent can make small, targeted changes directly:

- Edit only when the Git working tree is clean and James doesn't have the project open in KiCad, because his next save would overwrite the edit. Otherwise ask him first.
- Change only the fields the task names, and leave UUIDs and everything else as they are. A symbol in a sheet used more than once shares its fields with every instance of that sheet, so ask James before editing it.
- Make anything the schematic defines, such as a value, footprint assignment or net name, in the schematic, and update any `.kicad_dru` rule that names a renamed net. A footprint renamed in the board keeps its old pads and hides the change from DRC's schematic parity check, and the next Update PCB from Schematic undoes a net renamed there. Edit `.kicad_pcb` only for board-only details, such as silkscreen text.
- Run ERC on the project's root schematic before and after a schematic edit, because ERC on one sheet misses connections to its parent. Run DRC before and after a board edit. Report only the new violations and show James the diff.
- `kicad-cli` can't carry a schematic change to the board. When the change reaches the board, such as a value, footprint or net, tell James to run Update PCB from Schematic in KiCad's editor, with "Replace footprints with those specified by symbols" ticked for a footprint change, and "Override locks" too if that footprint is locked.

## atopile

`ato` 0.15.9 is end-of-life. atopile has replaced the command-line tool with its app, and the parts service it picks parts from now needs a sign-in. Use `ato` only to rebuild an existing `.ato` project. In a fresh clone, `ato sync` installs its dependencies, then `ato build` updates the `.kicad_pcb` and BOM.

- Build only while `ato auth status` reports "Signed out", so the build can't pick parts. Don't create projects or pick parts, and don't ask James to sign in.
- If a build stops at "Sign-in required", report that the project needs part picking and suggest James continue it in the atopile app.
- The project has a board but no schematic, so take its BOM from `ato build` and check the board with `kicad-cli pcb drc`. Export fabrication files only when James asks for them and has finished the layout.

## Details

The homelab repository owns install and version details. When you need more than this skill gives, read the matching section under `~/Projects/homelab` through the `homelab` skill:

- `hosts/macos/README.md#solidcraft` for the desktop app and local MCP entries.
- `stacks/epic/solidcraft/README.md` for the shared server on Epic.
- `hosts/macos/README.md#blender` and `#agent-mcp-servers` for Blender, the MCP servers and printer settings on Studio, and `stacks/epic/studio-mcp/README.md` for how Executor reaches them.
- `hosts/macos/README.md#electronics-design` for KiCad, `ato` and Backplane on the Macs.
- `hosts/truenas/epicdev/README.md#development-tools` for KiCad and `ato` on EpicDev.
- The KiCad proposal under "Executor and development access" in `docs/backlog.md` for the deferred shared KiCad MCP server.
