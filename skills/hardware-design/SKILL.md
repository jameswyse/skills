---
name: hardware-design
description: Use when designing or changing a 3D part, enclosure or printable model, or a circuit, schematic or PCB, or when checking or exporting a CAD, KiCad or atopile project.
---

# Hardware design

| Job                                                                                                  | Tool                | Where                                                                            |
| ---------------------------------------------------------------------------------------------------- | ------------------- | -------------------------------------------------------------------------------- |
| Mechanical parts, enclosures, brackets and printable models, with their renders and STEP, STL or 3MF | SolidCraft          | Executor's `solidcraft` app, from any agent                                      |
| A new circuit written as code and compiled to a KiCad layout and BOM                                 | atopile's `ato`     | EpicDev, Studio or Mini                                                          |
| ERC, DRC, BOM, Gerbers, netlists, plots, board renders and STEP exports for a KiCad project          | KiCad's `kicad-cli` | Studio or Mini, or EpicDev when the repository holds every library the job needs |
| Placing, routing and finishing a board                                                               | KiCad's editor      | Studio or Mini, driven by James                                                  |
| An interactive electronics or mechanical session with in-app Claude agents                           | Backplane           | Suggest it to James for Studio or Mini. Other agents don't call it.              |

KiCad and atopile need a shell. An agent without one, such as a mobile or Executor-only agent, says it can't do that work and suggests James start the task on EpicDev, Studio or Mini. To run a command on another of these machines, use the `homelab` skill. Cloning a project's repository into a temporary folder there to check or export it is part of the request.

## SolidCraft

Read the app's skill before any SolidCraft call: `skills({app: "solidcraft", name: "solidcraft"})`. It owns the shared session rules, where designs are saved, which commands pause for James's approval, and when to use a Mac's local `solidcraft` MCP entry instead, which is only when James wants to watch the model being built on that Mac.

## KiCad

KiCad 10 is on Studio, Mini and EpicDev, with no MCP server or Executor app, so run `kicad-cli` from a shell. It is on the login shell's `PATH` on all three. On the Macs the full path is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.

- Check `kicad-cli <command> --help` for flags, because KiCad 10's differ from older releases.
- EpicDev has no desktop and none of KiCad's stock symbol, footprint or 3D model libraries. Use a Mac unless every symbol, footprint and 3D model the job needs is in the project's repository.
- Keep KiCad and atopile projects in Git repositories, not shared folders, so two machines never save over each other.
- Keep all three machines on one KiCad major version, because KiCad refuses files saved by a newer one. A major upgrade happens on all three together.
- Keep Backplane projects apart from stock KiCad projects. Backplane edits boards with its own KiCad 11 pre-release, and KiCad 10 may not open what it saves.

## atopile

`ato` compiles `.ato` files into a KiCad layout and BOM. Start with `ato create project`, add packages with `ato add`, install dependencies with `ato sync`, and compile with `ato build`, which updates the `.kicad_pcb` and BOM without KiCad. The installed release has no MCP server.

- A starter project builds offline. `ato add` and `ato sync` download packages, and a build that picks library parts needs the network and a signed-in `ato`. If `ato auth status` reports "Signed out", ask James to run `ato auth login`, because only he can sign in.
- An atopile project has a board but no schematic, so take its BOM from `ato build` and skip KiCad's ERC. After James finishes the generated layout in KiCad's editor, export its Gerbers and fabrication files with `kicad-cli pcb export`.

## Details

The homelab repository owns install and version details. When you need more than this skill gives, read the matching section under `~/Projects/homelab` through the `homelab` skill:

- `hosts/macos/README.md#solidcraft` for the desktop app and local MCP entries.
- `stacks/epic/solidcraft/README.md` for the shared server on Epic.
- `hosts/macos/README.md#electronics-design` for KiCad, atopile and Backplane on the Macs.
- `hosts/truenas/epicdev/README.md#development-tools` for KiCad and atopile on EpicDev.
- The KiCad proposal under "Executor and development access" in `docs/backlog.md` for the deferred shared KiCad MCP server.
