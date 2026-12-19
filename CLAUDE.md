# Setting up the daily job search for someone

When a person asks you to set up this job search (often with a resume uploaded), follow these steps in order. Keep their details out of git: `profile.md`, `config.json` and `prompt.out.md` are git-ignored, so never commit them or paste them into an issue or pull request.

1. **Read the resume.** Write `profile.md` in the shape of `profile.example.md`: experience with dates, total years, education, strong skills, results with numbers, certifications, and gaps (skills they don't have). Use only what the resume says.
2. **Ask what you can't infer**, in one round: target roles, level (years), cities and which comes first, remote yes or no, minimum salary in LPA, run days and time, and the time zone they live in (they may be in India or abroad; the jobs are always in India). Recommend the defaults in `config.example.json` where they fit.
3. **Write `config.json`** from `config.example.json`. Set `schedule.cron` with `CRON_TZ=<IANA zone>` in their local time. Build `linkedin_locations` in LinkedIn's spelling ("Pune, Maharashtra, India"). For companies they care about, run `python3 scripts/find_boards.py <names>` and add the boards that answer.
4. **Open the network.** Call get_environment, then update_environment with `add_allowed_hosts` for any of these hosts that are missing: www.linkedin.com, boards-api.greenhouse.io, job-boards.greenhouse.io, api.lever.co, jobs.lever.co, api.ashbyhq.com, jobs.ashbyhq.com, cutshort.io. The person approves this on a card.
5. **Publish the tracker.** Publish `tracker/tracker.html` as a new artifact (title "India job feed", icon "list"). Put the returned slug and URL into `config.json` as `tracker_slug` and `tracker_url`.
6. **Build the prompt:** `python3 scripts/make_prompt.py`. Fix anything it reports.
7. **Create the scheduled task** with create_trigger: name "India job search", the `cron` from config, `create_new_session_on_fire: true`, the full text of `prompt.out.md` as the prompt, notifications `{"email": true, "push": true}`. If the connectors parameter is refused, leave it out.
8. **Connectors:** tell the person to open the task's page (claude.ai/code/routines/<trigger id>) and add **Gmail** (required) and **Indeed** (optional) to the task. They must do this themselves. Then check with get_trigger that `mcp_connections` lists Gmail.
9. **Test:** fire the task once and check the run's result with get_session and list_events. Tell them whether the email went out and how many jobs it found. Point them to the email, the tracker page and the task page.

Never apply to jobs on their behalf, and never put their email address into the prompt: the run finds it from the Gmail connector.
