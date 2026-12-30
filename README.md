# integration-breach-response

[![tests](https://github.com/shankarajan/integration-breach-response/actions/workflows/tests.yml/badge.svg)](https://github.com/shankarajan/integration-breach-response/actions/workflows/tests.yml)

A supplier calls: their systems were breached, and your access token was in them. What could the attacker reach? What do you switch off first? Which reporting clocks have started?

This kit answers those questions from a file you prepare in advance, and gives you the playbook and forms for the rest.

It happened widely in August 2025, when tokens stolen from the Salesloft Drift chat integration were used to copy data from many companies' Salesforce accounts. [Google's write-up](https://cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift) is worth reading.

**Jump to:** [Start](#start) · [The first hours](#the-first-hours) · [Architecture](#architecture) · [Templates](#templates) · [Reporting clocks](#reporting-clocks) · [Before a breach](#before-a-breach) · [Limits](#assumptions-and-limits)

## Start

Requires Python 3.11 or later and has no dependencies.

```bash
git clone https://github.com/shankarajan/integration-breach-response.git
cd integration-breach-response
python -m breach_scope scope examples/inventory.json --compromised chat-widget
```

```text
Could be reached (worst case):
  0 hops  chat-widget (SaaS): internal data
  1 hops  servicenow (SaaS): confidential data
Revoke in this order:
  1. chat-to-servicenow: oauth-app snow-app into servicenow
  2. vcf-alerts-to-servicenow: oauth-app snow-app into servicenow
No logs, so assume the worst: chat-to-servicenow
```

The second line under "Revoke" is the surprise. Infrastructure alerts use the **same** credential as the chat tool, so switching it off also stops the alerts. Better to learn that now.

You can name a system, an integration or a credential after `--compromised`.

## The first hours

1. **Write down the time** you learned about it, with the time zone. Deadlines may count from here.
2. **Scope** with the command above.
3. **Save the logs** before they expire.
4. **Revoke**, following the [playbook](templates/revocation-playbook.md). If data is still leaving, do this first.
5. **Call your lawyer.** They decide what must be reported.
6. **Look for what the attacker left behind:** new keys, accounts, consent grants and mail rules.
7. **Search the exposed data for other secrets.** In many breaches, that is how the attacker moves on.

## Architecture

![Workflow from an alert, through scoping and containment, to reporting](docs/architecture.svg)

Open and edit in draw.io: [architecture](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fintegration-breach-response%2Fmain%2Fdocs%2Farchitecture.drawio) · [workflow](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fshankarajan%2Fintegration-breach-response%2Fmain%2Fdocs%2Fworkflow.drawio)

![The first hours of a breach, as a flowchart](docs/workflow.svg)

## Templates

| Template | Use it to |
|---|---|
| [Revocation playbook](templates/revocation-playbook.md) | Switch off access in Microsoft Entra, Azure Copilot, AWS, Google Cloud, VCF and SaaS |
| [Evidence log](templates/evidence-log.md) | Record what happened, and separate facts from assumptions |
| [Notification draft](templates/notification-draft.md) | Give your lawyer a clear first draft |
| [Tabletop exercise](templates/tabletop-exercise.md) | Practice in one hour, with no systems touched |

## Reporting clocks

```bash
python -m breach_scope clock --aware 2026-12-04T17:30+00:00 --material 2026-12-07T10:00+00:00
```

```text
Planning aid only. Counsel decides which rules apply.
  NIS2   early warning                  2026-12-05T17:30+00:00
  GDPR   supervisory authority          2026-12-07T17:30+00:00
  NIS2   incident notification          2026-12-07T17:30+00:00
  SEC    Form 8-K Item 1.05             2026-12-11
  HIPAA  affected individuals, latest   2027-02-02
```

| Rule | First deadline | Counts from | Source |
|---|---|---|---|
| GDPR | 72 hours, where feasible | Becoming aware of a personal data breach | [Article 33](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) |
| NIS2 | 24 hours, then 72 hours | Becoming aware of a significant incident | [Article 23](https://eur-lex.europa.eu/eli/dir/2022/2555/oj/eng), and national law |
| SEC | Four business days | Deciding that the incident is material | [SEC rule](https://www.sec.gov/newsroom/press-releases/2023-139) |
| HIPAA | Without unreasonable delay, 60 days at most | Discovery | [HHS guidance](https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html) |

**Not included:** US state laws, contracts, insurers, DORA, CIRCIA and laws outside the EU and US. Several of these can be **shorter**. Contracts are the ones most often forgotten.

This is general information, not legal advice.

## Before a breach

- [ ] Every integration is in the inventory, with an owner
- [ ] No two integrations share a credential
- [ ] Logs are kept for at least 90 days, somewhere the integration cannot delete them
- [ ] Someone on call has permission to revoke, on a weekend
- [ ] The playbook was tested on one real integration
- [ ] Your lawyer has seen the clock table and corrected it for you

## Inventory

It uses the same file as [cloud-integration-guardrails](https://github.com/shankarajan/cloud-integration-guardrails#inventory-reference), where every field is explained. Keep a copy outside the systems it describes, so you can still open it when they are down.

## Assumptions and limits

- Scope is the worst case, from your inventory. It is not proof of access. Only logs can show that.
- An integration missing from the file is missing from the answer.
- An attacker in a system is assumed to hold every credential kept there.
- Deadline maths counts weekends, and only the holidays you pass with `--holiday`.
- The playbook follows vendor documentation. It has not been tried in live accounts.

## File tree

```text
integration-breach-response/
├── breach_scope/
│   ├── scope.py        what could be reached, and what to revoke
│   ├── clock.py        first reporting deadlines
│   └── __main__.py     the command line
├── templates/          playbook, evidence log, notice and exercise
├── examples/inventory.json   fictional systems
├── tests/test_breach.py
├── docs/               diagrams, as images and editable draw.io files
└── LICENSE
```

Run the tests with `python -m pip install pytest` and `python -m pytest`.

## Questions and contributions

Issues and pull requests are welcome. **Never post details of a real incident.** If this helped you, a star helps others find it.

## License and trademarks

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by any vendor or authority named here. Diagrams were made with draw.io. Product names and icons belong to their owners.
