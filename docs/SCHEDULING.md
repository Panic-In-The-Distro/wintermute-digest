# Scheduling

Both products are plain commands, so any scheduler works. Pick run times a little **before** you want to read (the brief takes a few minutes; the digest about a minute), and run on a machine that is awake and online at that time.

## Windows: Task Scheduler (PowerShell)
```powershell
$python = (Get-Command python).Source
$dir    = "C:\path\to\wintermute-digest"
$action = New-ScheduledTaskAction -Execute $python -Argument "digest\news_digest.py" -WorkingDirectory $dir
$t1 = New-ScheduledTaskTrigger -Daily -At "05:30AM"
$t2 = New-ScheduledTaskTrigger -Daily -At "05:30PM"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable
Register-ScheduledTask -TaskName "WintermuteDigest" -Action $action -Trigger @($t1,$t2) -Settings $settings
```
For the agent-run brief, point the action at `brief\tools\run_brief.py` with `--slot 0530` and `--slot 1730` (one task each).

## macOS or Linux: cron
```cron
30 5  * * *  cd /path/to/wintermute-digest && python3 digest/news_digest.py >> digest.log 2>&1
30 17 * * *  cd /path/to/wintermute-digest && python3 digest/news_digest.py >> digest.log 2>&1
25 5  * * *  cd /path/to/wintermute-digest && python3 brief/tools/run_brief.py --slot 0530 >> brief.log 2>&1
25 17 * * *  cd /path/to/wintermute-digest && python3 brief/tools/run_brief.py --slot 1730 >> brief.log 2>&1
```
cron uses the machine's local time. On macOS you can use a launchd agent instead.

## Tips
- Keep API keys in `.env` or the scheduler's environment, never in the command line.
- Check the logs the first few mornings. A feed that fails is skipped; the pack lists fetch failures.
- If your machine sleeps, use "run as soon as possible after a missed start" (Task Scheduler: `StartWhenAvailable`).
- Run the brief on a tool and plan you are comfortable paying for: a brief reads a long pack, so cost scales with the number of sources and the window.
