# India job search automation (Claude scheduled task)

A daily search for jobs **in India** that runs by itself in the cloud with Claude, so your laptop can be off. It works from anywhere: you live in India or abroad, and you pick the time zone, time and days. Each run it:

1. Searches LinkedIn, Indeed, Cutshort and the career sites of about 35 companies (Greenhouse, Lever, Ashby) for jobs in Indian cities.
2. Keeps only **fresh** postings: first published since the previous run (normally the last 24 hours).
3. Drops **reposted** jobs and **LinkedIn Easy Apply** jobs.
4. Opens every remaining posting, scores it 0–100 against your resume, and writes why it fits and what's missing.
5. Adds the jobs to a private **tracker page** (one page with every job ever sent, filterable by day, city and fit).
6. **Emails you the report** from your own Gmail.

It never applies to anything. You read the list and apply yourself.

```
your time, your days ─▶ Claude cloud session ─▶ LinkedIn / Indeed / Cutshort / career sites
                                    │
                                    ├─▶ filter: fresh, not reposted, not Easy Apply, not already sent
                                    ├─▶ open + score each posting against profile.md
                                    ├─▶ update tracker page (claude.ai artifact)
                                    └─▶ email report (your Gmail)
```

## What you need

- A Claude plan that includes **Claude Code on the web** and **scheduled tasks** (claude.ai/code).
- A **Gmail** account, connected to Claude as a connector (for the email report).
- Optional: the **Indeed** connector (an extra job source).
- About 20 minutes for setup.

## Setup

### Fast way: let Claude set it up

1. Fork this repository on GitHub (or copy it into a private repository: `profile.md` and `config.json` hold your details, and they are git-ignored either way).
2. Start a session at [claude.ai/code](https://claude.ai/code) with your copy of the repository selected.
3. Upload your resume and say: **"Set up the daily job search for me using my resume."**

Claude follows [`CLAUDE.md`](CLAUDE.md): it asks a few questions (cities, roles, minimum salary, schedule), then writes your profile and config, publishes your tracker page, opens the network access, creates the scheduled task and runs it once so you can see the email. You still approve each step, and you add the connectors yourself (step 5 below).

### Manual way

**1. Describe yourself.** Copy `profile.example.md` to `profile.md` and replace it with your experience, skills, results with numbers, certifications, and the skills you *don't* have. The "gaps" line keeps the scores honest.

**2. Set your search.** Copy `config.example.json` to `config.json` and edit:

| Field | What it controls |
|---|---|
| `role_titles`, `experience_rule`, `skip_rule` | Which roles count, at what level |
| `primary_region`, `other_cities`, `include_remote_india` | Cities, with your main city ranked first |
| `min_salary_lpa` | Roles whose stated pay tops out below this are dropped |
| `search_keywords`, `linkedin_locations` | LinkedIn searches (use LinkedIn's own location spelling) |
| `indeed_keywords`, `indeed_cities` | Indeed searches |
| `boards` | Company career sites to check (see "Adding companies") |
| `schedule` | Your time zone, run time and days (the `cron` value is what you give the scheduled task) |
| `min_fit`, `max_jobs_per_run` | How strict, how many |

**3. Allow the job sites on the network.** Cloud sessions can only reach allowed sites. At claude.ai/code, open your cloud environment's settings and add these hosts to the allowed list (or ask Claude in a session to add them; it shows you an approval card):

```
www.linkedin.com
boards-api.greenhouse.io
job-boards.greenhouse.io
api.lever.co
jobs.lever.co
api.ashbyhq.com
jobs.ashbyhq.com
cutshort.io
```

**4. Publish your tracker page.** In a claude.ai/code session with this repository, say: *"Publish tracker/tracker.html as an artifact titled 'India job feed'."* Claude replies with the page's link and slug. Put them in `config.json` as `tracker_url` and `tracker_slug`. The page is private to you.

**5. Build the prompt and create the scheduled task.**

```bash
python3 scripts/make_prompt.py
```

This writes `prompt.out.md` and prints the schedule from `config.json`. The schedule uses your own time zone. The example is `CRON_TZ=Asia/Kolkata 0 9 * * 1-5`, which is 9 a.m. India time, Monday to Friday. Some others:

| You want | `cron` |
|---|---|
| 9 a.m. India time, weekdays | `CRON_TZ=Asia/Kolkata 0 9 * * 1-5` |
| 8 p.m. India time, every day | `CRON_TZ=Asia/Kolkata 0 20 * * *` |
| 7 a.m. London time, weekdays | `CRON_TZ=Europe/London 0 7 * * 1-5` |
| 2 p.m. Arizona time, weekdays | `CRON_TZ=America/Phoenix 0 14 * * 1-5` |
| 6 p.m. US Pacific time, every day | `CRON_TZ=America/Los_Angeles 0 18 * * *` |
| 8 a.m. Dubai time, Sunday to Thursday | `CRON_TZ=Asia/Dubai 0 8 * * 0-4` |

Update `time_label`, `timezone_label` and `days_label` to match, since they appear in the prompt. Then create the scheduled task at claude.ai/code. The easiest way is to ask Claude in a session: *"Create a scheduled task named 'India job search' that starts a new session each run, on the schedule `<cron>`, with the prompt in prompt.out.md, and turn on email and push notifications."*

Then open the task's page and add the connectors under its settings:
- **Gmail** (required, for the report email)
- **Indeed** (optional)

Connectors must be added to the task itself. Having them on your account isn't enough.

**6. Test it.** Ask Claude to "run the job search task now", or use the task page's run button. A run takes 30–45 minutes, mostly pauses so LinkedIn doesn't block it. You should get an email titled *"India jobs <date>: N new (fresh, no reposts, no Easy Apply)"*. Check spam the first time.

## Where to see results

- **Email:** your Gmail inbox. Search for "India jobs".
- **Tracker page:** every job from every run, with filters.
- **Task page** (claude.ai/code, scheduled tasks): each run's log and summary, including which sources failed.

## Changing things later

Edit `profile.md` or `config.json`, run `python3 scripts/make_prompt.py` again, and paste the new `prompt.out.md` into the task's prompt. Or just tell Claude in a session what to change ("run at 7 p.m. India time instead", "add Chennai", "only fit 75+") and it updates the task.

### Adding companies

Many companies publish jobs through Greenhouse, Lever or Ashby, which give exact posting times. To find a company's board name, try a few spellings:

```bash
python3 scripts/find_boards.py swiggy swiggyinstamart razorpay razorpaysoftwareprivatelimited
```

Add every name that answers to `boards` in `config.json`.

## How it works, and its limits

See [docs/how-it-works.md](docs/how-it-works.md): how freshness, reposts and Easy Apply are detected, which job sites can't be used (Naukri, Foundit, Instahyre, Wellfound and Hirist block automated access), and the known limits.

## Privacy and fair use

- `profile.md`, `config.json` and `prompt.out.md` are git-ignored. Don't commit your resume to a public repository.
- The report goes only to the Gmail account the connector is signed into.
- The search reads public job pages slowly, a few seconds apart, for personal use. It respects blocks and doesn't try to get around them. Sites' terms can change, so check them if you scale this up.
- It never applies to jobs or contacts anyone. Mass auto-applying hurts response rates and breaks most sites' terms.
