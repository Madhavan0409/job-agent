# Scheduling the daily run

The intended default is **07:00 local time**, dry-run, once a day. Nothing is submitted automatically unless you deliberately enable live mode for a specific domain.

## Option A — Windows Task Scheduler (recommended)

```powershell
cd job-agent
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 07:00
# Every 6 hours instead of once a day:
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 07:00 -EveryHours 6
```

`-EveryHours 6` registers a real repetition (`PT6H` for one day, renewed by the
daily trigger), verified with `Export-ScheduledTask`. It is not just documented.

What gets registered:

- Task name: `JobAgentDaily`
- Runs as the current user, interactive logon
- Daily at the chosen time
- `StartWhenAvailable` — catches up if the PC was asleep or off
- `AllowStartIfOnBatteries` / `DontStopIfGoingOnBatteries`
- 2-hour execution limit
- Hidden PowerShell window
- Calls `scripts\run_daily.ps1`, which:
  - activates `.venv` if present;
  - runs `python -m app.cli run-daily`;
  - writes console output to `%LOCALAPPDATA%\job-agent\logs\daily-YYYY-MM-DD.console.log`;
  - exits non-zero on failure.

Check it:

```powershell
Get-ScheduledTask -TaskName JobAgentDaily | Get-ScheduledTaskInfo
Get-ScheduledTaskInfo -TaskName JobAgentDaily | Format-List
```

Run it once now:

```powershell
Start-ScheduledTask -TaskName JobAgentDaily
```

Remove it:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Remove
```

### If registration fails

Some managed laptops block scheduled tasks. Fall back to `schtasks`:

```powershell
schtasks /Create /TN JobAgentDaily /SC DAILY /ST 07:00 ^
  /TR "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File \"C:\path\to\job-agent\scripts\run_daily.ps1\"" /F
```

Or run the script manually each morning. The agent does not need a schedule to be useful.

## Option B — run at logon

Useful on a laptop that is shut down overnight:

```powershell
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
  -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$PWD\scripts\run_daily.ps1`""
$trigger = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName "JobAgentAtLogon" -Action $action -Trigger $trigger -Force
```

Trade-off: every login triggers a run, so add your own guard if you log in several times a day.

## Option C — Unix cron

```cron
0 7 * * * cd /home/you/job-agent && .venv/bin/python -m app.cli run-daily >> "$HOME/.local/share/job-agent/cron.log" 2>&1
```

`run-daily` is dry by default. Use `--live` only with the two-key configuration described in `SECURITY.md`.

## What the schedule should run

| Goal | Command |
|---|---|
| Daily dry run, PDFs enabled | `run_daily.ps1` |
| Fast dry run, no PDFs | `run_daily.ps1 -NoPdf` |
| Prefer local LLM extraction | `run_daily.ps1 -Llm` |
| Lower the ceiling | `run_daily.ps1 -Target 10` |
| Re-score existing jobs only | `run_daily.ps1 -NoDiscover` |
| Live (authorised domains only) | `run_daily.ps1 -Live` |

The pipeline reports the real number prepared. If only 3 suitable roles exist, the report says 3; it does not fabricate 25.

## Sleep, power and network

- A desktop task cannot wake a sleeping laptop by default. Either keep the laptop awake at 07:00, or enable “start when available” (already set) so the run happens after wake.
- If the laptop is off for days, the task runs once when it next starts; it does not replay every missed day.
- The run needs internet for discovery and verification. Materials generation and the dashboard work offline; Ollama is optional.
- On battery, the run may be slower. PDF rendering uses Chromium and is the heaviest step. Use `-NoPdf` on very constrained machines.

## Logs and verification

| File | Contents |
|---|---|
| `%LOCALAPPDATA%\job-agent\logs\agent.log` | Structured application log |
| `%LOCALAPPDATA%\job-agent\logs\daily-YYYY-MM-DD.console.log` | Stdout/stderr of the scheduled run |
| `%LOCALAPPDATA%\job-agent\documents\reports\daily-YYYY-MM-DD-dry.md` | Human-readable daily report |
| Dashboard → **Runs** | Status, counts, duration, error, latest report |

Check the morning after installing:

```powershell
Get-Content "$env:LOCALAPPDATA\job-agent\logs\agent.log" -Tail 40
python -m app.cli status
```

## Notifications

Set `SMTP_ENABLED=1` and fill `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_TO` in `.env` to receive the daily summary by email. Use an app password. If SMTP fails, the run still completes; the failure is logged.

Telegram is also supported: set `TELEGRAM_BOT_TOKEN` (from @BotFather) and `TELEGRAM_CHAT_ID`. The daily digest is sent at most once per day, and strong new matches are alerted immediately with per-vacancy deduplication.

Independent web discovery is optional and free: run a SearXNG instance with the JSON API enabled and set `SEARXNG_URL`. Without it the `web_search` source reports "not configured" rather than pretending to search.

## Failure behaviour

- If discovery fails for one source, the other sources continue.
- If one job fails during preparation, that application is marked `failed` and the run continues.
- If the whole run fails, the `agent_runs` row is marked `failed` with the error, and the script exits non-zero so Task Scheduler shows a failure.
- Re-running is safe: discovery dedupes by URL, scored jobs are reused, and applications are unique per job/profile.

## Security notes

- The scheduled task runs with your user permissions. It can read your profile and write documents.
- Do not point `JOB_AGENT_DATA_DIR` at a shared or cloud-synced folder.
- Do not add `--live` to a schedule until you have watched several dry runs and verified the allow-list.
- The dashboard is not started by the scheduled task; it is only needed when you want to review or approve.
