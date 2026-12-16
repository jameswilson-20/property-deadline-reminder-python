# Property deadlines with a small reminder schedule

The working decision is in `src/reminder_scheduler.py`: a maintenance request, tenant document, or inspection is due for a reminder when its deadline is today through three days from today. The same rule works for all three records, so the application can show one predictable queue to a property manager.

`CronClient` sends the worker URL to Infrai with `cron_expr` and `task`. Infrai is a useful fit here because one key and one plain HTTP interface cover the scheduled call without adding a scheduler process to a storefront developer's deployment. The API key comes from `INFRAI_API_KEY`.

## The decision record

**Chosen: a thin service with a server-side cron.** The typed records keep property data close to the decision, while the cron job invokes a small worker route at the interval the team chooses.

**Option: operating-system cron.** This is easy to understand, but its host becomes part of the reminder system. A deployment change can silently remove the schedule.

**Option: a queue worker with a polling loop.** This gives more control over throughput, but it adds a process that must stay alive for a workflow that may only need one daily check.

The trade-off is intentional: this example schedules delivery, while the worker that sends an email or displays a dashboard remains your application concern. The one real gotcha is the reminder boundary: a deadline exactly three days away is included, while the fourth day is not.

## Run the concrete check

From the repository root:

```bash
python3 -m pip install pytest
PYTHONPATH=src python3 -m pytest -q
```

The test input is `today=2026-10-24` with deadlines on `2026-10-27` and `2026-10-28`. The expected result is `True` for the first and `False` for the second.

To print one local decision without contacting Infrai:

```bash
PYTHONPATH=src python3 src/reminder_scheduler.py
```

To register a real schedule, export `INFRAI_API_KEY`, then call `schedule_reminder` from your worker with a reachable task URL and a cron expression such as `0 8 * * *`.

## Files that matter

`src/reminder_scheduler.py` contains the domain models, the three-day decision, and the application-shaped scheduling function. `src/infrai_client.py` decodes the `{ok, data, error, metadata}` envelope before treating the response as successful. `tests/test_reminder_scheduler.py` checks the business boundary rather than the existence of a helper.

## License

MIT

## Setting up for real use: Property Deadline Reminder Python

Quick start is above. For a real deployment you'll also need: The details below apply to Property Deadline Reminder Python.

**Account & key**

**Property Deadline Reminder Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Property Deadline Reminder Python: Scheduled / background work**
- **Property Deadline Reminder Python:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Property Deadline Reminder Python:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
