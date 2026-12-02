# APIWatch

**Know when your API goes down.**

APIWatch is a lightweight, local-first API uptime and response-time monitor. Add endpoints, run checks, and inspect status codes, latency, and failures — without a hosted monitoring account.

> Early development: v0.1.0. This is a manual-check MVP, not a 24/7 hosted monitoring service.

## Features
- Monitor HTTP and HTTPS endpoints
- Record status code, response time, and error details
- Local SQLite history
- Configurable expected status codes and timeouts
- Terminal tables and JSON export
- No account, API key, or hosted service required

## Install
Requires Python 3.10+.

```bash
git clone https://github.com/heyimmahin-afk/apiwatch.git
cd apiwatch
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\Activate.ps1
pip install -e ".[dev]"
```

## Quick start
```bash
apiwatch add https://api.example.com/health --name production
apiwatch list
apiwatch check
apiwatch history production
apiwatch export history.json
```

## Commands
| Command | Description |
|---|---|
| `apiwatch add URL --name NAME` | Add an endpoint |
| `apiwatch list` | List configured endpoints |
| `apiwatch remove NAME` | Remove endpoint and history |
| `apiwatch check` | Check all endpoints once |
| `apiwatch check NAME` | Check one endpoint |
| `apiwatch history NAME --limit 20` | Show recent history |
| `apiwatch export FILE` | Export checks as JSON |

## Privacy and safety
Configuration and history stay in a local SQLite database. Response bodies are not stored. This MVP does not support authorization headers or secret storage. Only monitor systems you own or are authorized to check.

Checks are manual in this version. Use cron, Task Scheduler, or another scheduler to run `apiwatch check` periodically.

## Development
```bash
pip install -e ".[dev]"
pytest
ruff check .
```

## Roadmap
- [ ] Background scheduler and configurable intervals
- [ ] Availability and latency trend summaries
- [ ] HTML status report
- [ ] Slack/Discord notifications
- [ ] YAML configuration
- [ ] GitHub Actions workflow

Issues and pull requests are welcome. Please include tests for bug fixes and new behavior.
