# How it works

Each run is a fresh Claude cloud session started by a scheduled task. The session gets the prompt built from `prompt/daily-job-search.template.md`, plus the Gmail (and optionally Indeed) connector tools, and works through these steps.

## 1. Read the tracker

The tracker page (`tracker/tracker.html`, published as a private claude.ai artifact) stores every job already sent, as JSON inside `<script type="application/json" id="feed">`. The run reads it first so it never sends the same job twice. At the end it appends the new run and jobs, then republishes the page.

Job fields: `run, rank, title, company, location, city, posted, age_days, exp, salary, applicants, fit, why, gaps, url, source`.

## 2. Collect postings from every source

| Source | How | Freshness signal |
|---|---|---|
| Greenhouse | `boards-api.greenhouse.io/v1/boards/<slug>/jobs` | `first_published` (exact time) |
| Lever | `api.lever.co/v0/postings/<slug>?mode=json` | `createdAt` (exact time) |
| Ashby | `api.ashbyhq.com/posting-api/job-board/<slug>` | `publishedAt` (exact time) |
| Indeed | Indeed connector (`search_jobs`, `get_job_details`) | "Posted on" date |
| Cutshort | public listing pages; job data is in the page's `__NEXT_DATA__` JSON | `jobFactSummary.postedDate` |
| LinkedIn | public guest endpoints `jobs-guest/jobs/api/seeMoreJobPostings/search` (with `f_TPR=r86400` for 24 hours) and `jobs-guest/jobs/api/jobPosting/<id>` | "N hours ago" on the posting |

LinkedIn answers HTTP 429 when requests come too fast, so the run waits 4–6 seconds between requests and 15 seconds after a 429. That waiting is most of the 30–45 minute run time.

## 3. Filter

- **Fresh:** first published since the previous scheduled run (normally 24 hours; longer after days with no run, at most 4 days). For career boards it uses the original creation time, never "updated".
- **No reposts:** LinkedIn only shows the "Reposted" label to signed-in users, so the public pages can't be checked for it. Instead the run uses the **job ID**: LinkedIn IDs increase over time, and a repost keeps its original ID. The run takes the highest ID it saw that day and drops any job more than 3,500,000 below it (about a week of LinkedIn postings), because that job was created long before it was "posted". It also drops any job already in the tracker, and any job with the same company and nearly the same title. The cutoff is set by `linkedin_repost_gap` in the config.
- **No Easy Apply:** on a LinkedIn posting page, the apply button's tracking name starts with `public_jobs_apply-link-offsite` (company site, kept; it may have a suffix such as `_contextual`) or `public_jobs_apply-link-onsite` (Easy Apply, dropped). On Indeed, "Easily apply" jobs are dropped.
- **Your rules:** titles, years asked, cities, and stated pay below your minimum.

## 4. Verify and score

Every job that survives is opened and read. Only what the posting states is recorded; anything missing is written as "not stated" or "Unknown", never guessed. Fit (0–100) estimates the chance of getting an interview: required skills and years against `profile.md`, level, and city priority. Each job gets a "why" (the matching skills and the matching result from the resume) and "gaps".

## 5. Email

The run finds the Gmail account's own address from its sent mail and sends one HTML email to that address only. The email has the counts, a per-source line, the number of reposts dropped, and a table of every job. A short email still goes out on days with nothing new.

## Sites that can't be used

| Site | Why |
|---|---|
| Naukri | Automated access is refused. |
| Foundit, Hirist | Jobs load only through JavaScript in a browser; the page itself has no job data. |
| Instahyre | Returns 403 to automated requests. |
| Wellfound | Behind a Cloudflare browser check. |

The search doesn't try to get around any of these.

## Known limits

- **Most jobs still come from LinkedIn.** Most Indian companies post there first; the other sources add a few a day at most.
- **The repost cutoff is an estimate.** A rare genuine job published days after it was drafted can be dropped, and a repost of a job created only days earlier can get through.
- **Rate limits cause gaps.** LinkedIn or Indeed refusals mean some postings can't be read on a given day. The email says which sources failed.
- **Salaries are usually unknown.** Most Indian postings don't state pay.
- **Career-board names change.** If a board starts returning "not found", look it up again with `scripts/find_boards.py`.
