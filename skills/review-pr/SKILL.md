---
name: review-pr
description: Use when asked to review someone else's pull request, or to draft or post a review comment on one. For the user's own change, use code-review.
---

# Pull request reviews

Run the detailed review for another author's pull request, then give the author one review comment they can act on without seeing the review run. Use "writing" for the prose.

## Authority

Posting a review contacts the author. A request to leave, post, or submit the review authorises posting one review comment on that pull request. Otherwise return the draft. A re-review is a new review, so earlier authority to post doesn't cover it. Always submit with the comment event, never approve or request changes. Follow the global rule for posting on the user's behalf.

## Workflow

1. **Find the pull request.** Run `gh pr view <ref> --json url,number,title,body,author,headRefName,baseRefName,baseRefOid,headRefOid,closingIssuesReferences`, then `gh api user --hostname <pull request host> --jq .login`. If the author is the user, switch to "code-review" and stop this workflow.
2. **Check it out in a worktree.** Use a full clone whose remote URL matches the base repository, or make a full clone in the temporary directory. Run `git fetch <remote> <baseRefName> pull/<number>/head`, confirm `baseRefOid` and `headRefOid` exist with `git cat-file -e`, and repeat step 1 when either is missing. Then run `git worktree add --detach <new mktemp -d directory>/pr-<number> <headRefOid>`. Leave the current checkout alone.
3. **Gather the spec and earlier reviews.** Read the linked ticket or issue from the closing references, or a ticket key in the title, body, or branch name, through its tracker. Read every review and review thread on the pull request, including bot comments. The user's earlier reviews from this skill contain the "How this review was run" footer. Note the commit each one covered.
4. **Review.** Follow [Three-axis code review](../code-review/references/detailed.md) at full depth in another-author mode. Review the worktree read-only with `--base <baseRefOid>` and the ticket, title and body as the spec. Give each reviewer the worktree path and earlier findings and threads. Raise an existing point only with new evidence. On a re-review cover the whole PR and note what the new commits resolved. Make no fixes.
5. **Choose what to post.** Include actionable findings, questions about requirements and accepted risks. Drop personal preferences and points already covered in a thread. Count dropped findings in the footer.
6. **Write the comment** with [the comment template](references/comment-template.md). Use the detailed review's priorities and ID prefixes. Number only posted items. On a re-review keep earlier IDs and continue after the highest number.
7. **Post when authorised.** When one of the user's earlier reviews from this skill already covers `headRefOid`, don't post again. Otherwise write the comment to a file in the temporary directory and pin it to the reviewed commit:

   ```bash
   gh api --hostname <host> repos/<owner>/<repo>/pulls/<number>/reviews \
     -f commit_id=<headRefOid> -f event=COMMENT -F body=@<file>
   ```

   Confirm it with `gh pr view <url> --json reviews,headRefOid`. When the returned head differs from the reviewed `headRefOid`, say in the report that the newer commits weren't reviewed.
8. **Log the time.** When step 3 found no earlier review by the user's login, use "timesheet" to log this review as 15 minutes the user gave, under its ticket's key when it has one. The review request authorises that entry. Leave a re-review out of the timesheet, without offering to log it, unless the user asks.
9. **Clean up and report.** Remove the worktree with `git worktree remove --force <absolute path>`, then its temporary directory and any clone you made. Report the review link, or the draft when nothing was posted, the posted counts, the time entry, and the full run report.
