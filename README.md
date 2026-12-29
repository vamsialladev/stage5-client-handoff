# Handoff Results Explorer (Stage 5)

**Can a hotel's own team run its AI systems when the builder has left? A page with the readiness list, 77 real health checks, the service
levels and the runbooks.**

> **Simulated client, synthetic data.** The health checks are real: a daily job looks at two public demo apps.

**Demo video:** [a walk through the production and handoff documents](https://vamsialla.com/projects/production-and-handoff.html#demo)
(AI-narrated, for Stages 4 and 5). It was made before this page, so it does not show it.

**Live app:** [Handoff Results Explorer](https://stage5-client-handoff-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It is read-only and calls no model.

## At a glance

| | |
|---|---|
| Problem | "Who gets told when it is down? What do I do if it says something wrong? How do I switch it off?" |
| Answer | A checklist, a daily check, limits for speed and cost, and eight runbooks |
| Measured | 77 checks of two apps from October 15 to December 27, 2026: 134 of 154 times up, 20 asleep, 0 down |
| Not finished | 3 of 22 checklist items are open. They need the owner's own accounts |
| Cost | This page calls no model |

## The problem

The [handoff package](https://github.com/vamsialladev/hotel-ai-handoff) says what should happen. This page shows what did happen: the
result of each daily check was only in GitHub's logs, and GitHub deletes those after a while.

## What it does

| Tab | What it shows |
|---|---|
| Is it ready? | The checklist, open items first |
| Is it up? | Every daily check of the two apps |
| Service levels | Measured speed and cost beside their limits, and who gets the alarm |
| Do the apps answer? | One question to each of five live apps, and whether the answer was right |
| Runbooks | Eight situations: five incidents with their warning signs, three planned jobs, and how to check that it worked |
| Evidence | Every headline figure with its file, and where each source file came from |

## Architecture

```mermaid
flowchart LR
    A[hotel-ai-handoff and eval-harness, public repositories] -->|unchanged copies, with hashes| B[source/]
    L[Logs of the daily health check] -->|exported 2026-12-28| B
    B -->|tools/build_reports.py| C[reports/*.json]
    C --> D[Streamlit page]
    E[figures.toml: published values] -->|a test compares| C
```

The page reads files only. See [the decisions](docs/DECISIONS.md).

## Results

| What | Result | Careful |
|---|---|---|
| App down | 0 of 154 | One look a day. A short outage between two looks would not show |
| App asleep | 20 of 154 | Free hosting. A visitor then waits about a minute |
| Error rate | Judged 1 time in 150 | It needs 5 requests in a day, and these demos have few visitors. So this goal is hardly tested |
| Speed, 95 of 100 | 2.93 s and 8.33 s | Limits: 4 s and 12 s. From a release test, not from visitors |
| Cost for 1,000 | $0.18 and $1.24 | Limits: $0.50 and $2.00. From the same test |
| Live apps that answered | 5 of 5 | One question each. One answer left out an exception for Platinum members |

## Design at scale

| Question | Answer |
|---|---|
| Model choice | The apps use Claude Haiku 5.5. This page uses none |
| Personal data and separate clients | The saved checks hold counts only, no question and no name |
| 10,000 to 1 million users | One look a day is not enough for a real service. It would need checks every minute and always-on hosting |
| Monitoring, and catching made-up answers | The daily job opens an issue when an app is down. It cannot see a wrong answer: the tests and the staff reports do that |
| When it breaks | The runbooks cover it. This page can go back one commit |

## Run locally

```bash
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

Tests: `python -m pip install -r requirements-dev.txt`, then `python -m pytest`. Rebuild the reports: `python -m tools.build_reports`.

## Limitations

- No real client team took over these systems, and no one has used the runbooks in a real outage.
- The saved checks end on December 27, 2026. The page does not update itself.
- The alarm for an app that is down never had to fire. It is tested with recorded answers only.
- Built with an AI coding assistant (Claude Code), under my direction. No outside person has reviewed it.

By Vamsi Alla · [Case study](https://vamsialla.com/projects/production-and-handoff.html) · [MIT License](LICENSE) · [Security](SECURITY.md)
