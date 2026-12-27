> [!NOTE]
> 🤖 {Model} responding on behalf of James

{In one or two sentences, say what should hold the merge and why, or that nothing blocks it. Distinguish worthwhile improvements.}

## Findings and questions

### F1 [P1] {The problem in plain words, such as "Orders can be saved with an unlocked price"}

[`{path}:{line}`]({pull request repository URL}/blob/{headRefOid}/{path}#L{start}-L{end})

{Who encounters the problem, what triggers it and what goes wrong. Cite the decisive evidence and say what you inferred. For a test gap, name the regression it could miss.}

{The smallest fix and why it earns its cost, in a sentence or a short `diff` block.}

### Q1 {A question about the requirements in plain words, such as "Should archived orders be exported?"}

{Quote the requirement, describe what the change does instead, and ask which behaviour the author intends. Link the code when the question maps to it. Questions have no priority.}

{Order P0 to P2 findings by priority, with questions last. Omit empty sections.}

## Low-priority findings

- F4 [P3] {The problem and its fix in one line}, in [`{path}:{line}`]({link as above}). {Include this section only with P3 findings, which appear nowhere else.}

## Accepted risks

- R1 {The risk and why its fix isn't worth the complexity, in one line}, in [`{path}:{line}`]({link as above}). {Include this section only with accepted risks.}

## Resolved since the last review

- F2 {Earlier finding, and the commit that resolved it. Include this section only on a re-review.}

<details>
<summary>How this review was run</summary>

{Briefly name the reviewers, scope and verification gaps.}

Posted {n} findings ({p0} P0, {p1} P1, {p2} P2, {p3} P3), {q} questions, and {a} accepted risks.

</details>

{Write to the author directly, as one engineer to another. Use the codebase's terms, skip praise and filler, and leave out anything that needs the review run's context, such as local paths, prompts or model output.}
