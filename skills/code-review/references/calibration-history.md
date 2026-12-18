# Calibration history

One row per month per calibration run. [Calibration](calibration.md) adds rows. Compare miss rates
only between rows with the same method. The baseline rows came from a manual classification before
the script existed, so the first script run sets the comparable baseline. Rows marked `new comments`
count only the comments made since the previous run, and classify them with the fix gate that step 3
gained on 05/12/2026. Under it, a finding about a form nobody writes is an accepted risk, where
earlier runs counted it as a miss.

| Month   | Calibrated | Method                                                       | Pull requests | Comments | Misses | Miss rate |
| ------- | ---------- | ------------------------------------------------------------ | ------------- | -------- | ------ | --------- |
| 2026-09 | 19/10/2026 | Baseline: PRs created, all repositories                      | 6             | 6        | 2      | 0.33      |
| 2026-10 | 19/10/2026 | Baseline: PRs created, all repositories                      | 110           | 206      | 150    | 1.36      |
| 2026-10 | 19/10/2026 | Script: merged PRs, bot-commented repositories               | 33            | 56       | 50     | 1.52      |
| 2026-10 | 15/11/2026 | Script: merged PRs, bot-commented repositories               | 12            | 3        | 3      | 0.25      |
| 2026-11 | 15/11/2026 | Script: merged PRs, bot-commented repositories               | 75            | 23       | 14     | 0.19      |
| 2026-11 | 06/12/2026 | Script: merged PRs, bot-commented repositories, new comments | 100           | 59       | 3      | 0.03      |
| 2026-12 | 06/12/2026 | Script: merged PRs, bot-commented repositories, new comments | 156           | 5        | 3      | 0.02      |
| 2026-12 | 11/12/2026 | Script: merged PRs, bot-commented repositories, new comments | 37            | 4        | 1      | 0.03      |
| 2026-12 | 18/12/2026 | Script: merged PRs, bot-commented repositories, new comments | 26            | 3        | 1      | 0.04      |

## Over-fixes

One row per kind of fix per calibration run. Compare shares only between rows with the same method.

| Period                   | Calibrated | Method                                           | Kind of fix                     | Sampled | Earned | Over-fixes | Unclear |
| ------------------------ | ---------- | ------------------------------------------------ | ------------------------------- | ------- | ------ | ---------- | ------- |
| 20/11/2026 to 04/12/2026 | 05/12/2026 | Baseline: 40 fixes from round-two manifests      | Adds production logic           | 18      | 8      | 6          | 4       |
| 20/11/2026 to 04/12/2026 | 05/12/2026 | Baseline: 40 fixes from round-two manifests      | Wording, tests, or organisation | 22      | 19     | 0          | 3       |
| 05/12/2026 to 06/12/2026 | 06/12/2026 | Sample: fixes from run reports and round commits | Adds production logic           | 15      | 9      | 3          | 3       |
| 05/12/2026 to 06/12/2026 | 06/12/2026 | Sample: fixes from run reports and round commits | Wording, tests, or organisation | 107     | 106    | 0          | 1       |
| 06/12/2026 to 11/12/2026 | 11/12/2026 | Sample: fixes from run reports and round commits | Adds production logic           | 55      | 42     | 6          | 7       |
| 06/12/2026 to 11/12/2026 | 11/12/2026 | Sample: fixes from run reports and round commits | Wording, tests, or organisation | 232     | 231    | 0          | 1       |
| 11/12/2026 to 18/12/2026 | 18/12/2026 | Sample: fixes from run reports and round commits | Adds production logic           | 54      | 41     | 8          | 5       |
| 11/12/2026 to 18/12/2026 | 18/12/2026 | Sample: fixes from run reports and round commits | Wording, tests, or organisation | 191     | 191    | 0          | 0       |
