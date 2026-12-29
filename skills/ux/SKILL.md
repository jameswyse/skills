---
name: ux
description: Use when designing, building, or reviewing a user-facing interface, including interaction, visual design, accessibility, interface copy, and motion.
---

# UX

This skill owns experience, interaction, visual presentation, accessibility, interface copy, and motion decisions. Use the smallest set of installed specialist skills that covers the request, let the project's design rules override them, and when one is missing, continue without recreating it from memory.

## Experience first

Explain trade-offs from the perspective of the person completing the task. Put their experience ahead of implementation convenience. Prefer fewer polished features and keep only controls that support the central workflow.

- When the user asked to explore a design, prototype before committing to production code.
- Refine transitions, alignment, spacing, feedback, and error states.

## Route the task

- For a generated HTML report, use "html-report".
- Three interface skills are user-invoked, so you can only recommend them, and only when one is installed and fits the request: `interface-review` reviews uncommitted changes, a branch, a commit range, or a pull request for interface quality. `variant` builds several genuinely different versions of one piece of UI behind a picker. `explain-interface` explains how a live interface or named visual effect was built, or reconstructs it from a screenshot. When you recommend one, continue the requested work with the tools you can use yourself.
- Give each design decision one owner, and load that skill before the edit it governs. Before changing an icon or a surface detail such as alignment, radius, or shadow, load `better-ui`. Before changing a transition or an animation, load `better-motion`, which owns motion values and behaviour. Before changing focus, keyboard behaviour, a dialog, a screen-reader announcement, a transition, or an animation, load `better-accessibility`, which owns reduced-motion requirements. For a UX review or implementation brief, name `ux` and each applicable specialist in the prompt.

## Interface copy

Load `better-microcopy` before drafting, changing or reviewing any interface copy, even one label, hint, error or message, and when building UI that adds copy. Name it in briefs for that work. Match nearby terms, case and voice. Name the action on buttons and the destination on links. Say what went wrong and what the person can do next. Check the wording against what the product does.

Also load `better-writing` before drafting or reviewing a whole flow, longer copy, a terminology change across screens, or wording that affects money, consent, access or data loss. Include it in briefs only for those checks.

## Avoid generated-page defaults

When the brief and the project's design rules leave a visual choice open, don't spend it on what generated pages reach for whatever the subject:

- The same typefaces: Inter, Roboto, Arial and system UI stacks, Geist and Space Grotesk for sans, and Instrument Serif, Fraunces and Playfair Display for serif display. Choose typefaces for this brief.
- Pill-shaped, fully rounded buttons and tags.

Use one when the brief or the project's design system calls for it.

## Verify native mobile controls on a device

Emulated touch and responsive modes don't show native mobile controls, such as date, time, and select pickers. When a change depends on how one behaves, ask me to check it on a real device before reporting the change done.
