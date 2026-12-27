---
name: review-pr
description: Use when asked to review someone else's pull request, or to draft or post a review comment on one. For the user's own change, use code-review.
---

# Pull request reviews

Review someone else's pull request with "code-review", then give the author one review comment they can act on without seeing the review run. Use "writing" for the prose.

## Authority

Posting a review contacts the author. A request to leave, post, or submit the review authorises posting one review comment on that pull request. Otherwise return the draft. A re-review is a new review, so earlier authority to post doesn't cover it. Always submit with the comment event, never approve or request changes. Follow the global rule for posting on the user's behalf.

## Workflow

1. **Find the pull request.** Run `gh pr view <ref> --json url,number,title,body,author,headRefName,baseRefName,baseRefOid,headRefOid,closingIssuesReferences`, then `gh api user --hostname <pull request host> --jq .login`.
2. **Check it out in a worktree.** Use a full clone whose remote URL matches the base repository, or make a full clone in the temporary directory. Run `git fetch <remote> <baseRefName> pull/<number>/head`, confirm `baseRefOid` and `headRefOid` exist with `git cat-file -e`, and repeat step 1 when either is missing. Then run `git worktree add --detach <new mktemp -d directory>/pr-<number> <headRefOid>`. Leave the current checkout alone.
3. **Gather the spec and earlier reviews.** Read the linked ticket or issue from the closing references, or a ticket key in the title, body, or branch name, through its tracker. Read every review and review thread on the pull request, including bot comments. The user's earlier reviews from this skill contain the "How this review was run" footer. Note the commit each one covered.
4. **Review.** Use "code-review" read-only in the worktree with `baseRefOid` as the base and the ticket, title and body as the brief. Use the author's repository rules. Give reviewers the worktree path and earlier findings. Raise an existing point only with new evidence. On a re-review cover the whole PR and note what the new commits resolved.
5. **Choose what to post.** Include actionable findings, questions about requirements and accepted risks. Drop personal preferences and points already covered in a thread.
6. **Write the comment** with [the comment template](references/comment-template.md). Number only posted items. Use P0 for security, lost or corrupt data or outages in normal use, P1 for other ordinary failures, P2 for unusual failures or maintenance costs and P3 for minor wording or naming issues. On a re-review keep earlier IDs and continue after the highest number.
7. **Post when authorised.** When one of the user's earlier reviews from this skill already covers `headRefOid`, don't post again. Otherwise write the comment to a file in the temporary directory and pin it to the reviewed commit:

   ```bash
   gh api --hostname <host> repos/<owner>/<repo>/pulls/<number>/reviews \
     -f commit_id=<headRefOid> -f event=COMMENT -F body=@<file>
   ```

   Confirm it with `gh pr view <url> --json reviews,headRefOid`. When the returned head differs from the reviewed `headRefOid`, say in the report that the newer commits weren't reviewed.
8. **Log the time.** When step 3 found no earlier review by the user's login, use "timesheet" to log this review as 15 minutes the user gave, under its ticket's key when it has one. The review request authorises that entry. Leave a re-review out of the timesheet, without offering to log it, unless the user asks.
9. **Clean up and report.** Remove the worktree with `git worktree remove --force <absolute path>`, then its temporary directory and any clone you made. Report the review link, or the draft when nothing was posted, the posted counts, the time entry, and the run report.
