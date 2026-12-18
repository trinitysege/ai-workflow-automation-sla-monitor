# Workflow Automation & SLA Monitor


> **Portfolio directory:** [View the complete AI & Data Work Portfolio](https://github.com/trinitysege/python-data-annotation-validation-tool/blob/main/EMPLOYER_PORTFOLIO.md) for all 12 demonstrations, role mapping and live app links.

[![Python CI](https://github.com/trinitysege/ai-workflow-automation-sla-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/trinitysege/ai-workflow-automation-sla-monitor/actions/workflows/ci.yml)

A small, auditable workflow-automation demonstration for an operations or customer-support team. It takes a queue of incoming support tickets, validates the records, assigns a priority, routes each ticket to a specialist queue, checks the service-level target, and creates a reviewable action log.

> **Scope and honesty:** the workflow uses deterministic, documented rules. It is not an LLM agent, does not connect to Zendesk/Jira/email, and does not execute external actions. It produces proposed routing and next steps for a human operator. Sensitive cases are explicitly held for human review.


## Live demo

[Open the deployed Streamlit application](https://trinitysege-ai-workflow-automation-sla-monitor-app-ggaae9.streamlit.app/)

## What this demonstrates

- **Automation design:** repeatable intake → validation → classification → routing → SLA monitoring → audit output.
- **Operational controls:** duplicate-ID checks, input validation, explainable rule labels, and a human-approval gate.
- **Practical deliverables:** filterable work queue, team/priority/SLA summaries, and CSV exports for downstream systems.
- **Testability:** priority, routing, SLA breach, sensitive-case review, and sample-batch tests.

## Workflow preview

![Workflow stages from intake through audit](assets/workflow_preview.svg)

The app generates downloadable audit and queue-summary CSV files for the included 48-record synthetic sample. Rebuild the dataset with `python scripts/generate_sample_data.py`.

## Run locally

```bash
git clone https://github.com/trinitysege/ai-workflow-automation-sla-monitor.git
cd ai-workflow-automation-sla-monitor
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Select the included sample dataset or upload a CSV and choose **Run automation workflow**.

## Input format

Required columns: `ticket_id`, `created_at`, `subject`, `description`, `channel`, `customer_tier`, `ticket_age_minutes`, `status`. Status must be Open, Pending, or Closed. IDs must be unique and ticket age must be numeric and non-negative. An input template is provided in `data/incoming_tickets.csv`.

## Example run result (synthetic sample)

The included 48-record batch produces a priority, team, SLA status, recommended next action and audit rule for every ticket. In the packaged reference output, 17 records are marked for human review and 17 non-closed tickets are flagged as SLA-breached. These figures describe only the sample file and the current rule thresholds.

## Demonstration rules

| Decision | Example logic |
|---|---|
| Urgent | Security breach, account takeover, exposed data, system-wide outage, or fraud language |
| High | Cannot log in, service down, failed payment, locked-out user, or aged Enterprise request |
| Medium | Business/Enterprise tier or older request |
| Low | Remaining standard requests |
| Routing | Keyword map to Security & Trust, Platform Support, Payments, or Customer Care |
| SLA targets | Urgent 1h, High 4h, Medium 12h, Low 24h |
| SLA state | Breached at 100% of target; At risk at 75%; otherwise On track |
| Human gate | Sensitive security/fraud and legal/regulatory text requires human review |

The rules are intentionally simple so an interviewer can inspect and challenge them. They should be calibrated against a real organisation's policy before operational use.

## Repository structure

```text
app.py                         Streamlit workflow demonstration
automation_engine.py           Validation, decision rules, SLA and audit logic
scripts/generate_sample_data.py  Rebuild the deterministic synthetic tickets
data/incoming_tickets.csv      Synthetic sample queue (48 records)
tests/                         Automated tests
reports/                       Example workflow audit and queue summary
assets/                        Workflow diagram preview
.github/workflows/ci.yml       GitHub Actions test workflow
```

## Tests and CI

```bash
python -m pytest -q
```

GitHub Actions runs the test suite on pushes, pull requests, and manual dispatch. The badge above reflects the repository's latest workflow state once published.

## Practical role simulation

**Scenario:** a support-operations analyst receives a mixed queue containing account-access issues, billing questions, potential fraud and routine enquiries. The analyst imports the file, runs the workflow, checks breached/at-risk tickets, reviews security/legal holds, and exports a queue and audit report. This mirrors a common operations-automation task without claiming access to a production ticketing platform.

## What the result demonstrates

A reproducible batch of ticket records can be converted into structured operational recommendations with traceable rules and a clear human-review boundary. Useful next steps for a production build would be a ticketing-system API adapter, policy configuration, role-based approvals, persistent event logs, monitoring and load testing.

## Data and limitations

All included tickets are fictional synthetic examples created for demonstration. No customer information is used. Keyword routing can miss context and can generate false positives; the human review gate is not a complete security classifier. SLA age is supplied in the dataset rather than inferred from a live clock.
