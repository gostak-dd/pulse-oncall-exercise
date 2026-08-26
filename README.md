# Pulse -- on-call impact ranker

We ingest incident telemetry from a customer's on-call rota and tell their
engineering leads who is actually carrying the pager well. Today that product
does not exist. You are going to build the first version of it in 50 minutes.

Input: a quarter of raw incident events. Output: a ranked leaderboard of
responders, and a number that says how much that ranking agrees with the SRE
lead's own judgment.

No third-party dependencies. Standard library only, Python 3.9+.
**No pandas, no numpy, no scipy** -- that constraint is deliberate.

```
.
├── main.py          # near-empty. this is yours.
├── enrichment.py    # stand-in for a hosted text-analysis API. don't edit it.
└── data/
    ├── incidents.jsonl   # 2,929 events across 450 incidents, 14 responders
    └── golden.json       # the SRE lead's labels
```

## Run it

```bash
python main.py
```

It already runs. Keep it that way -- at every checkpoint, `python main.py`
should print something useful. Working beats complete.

## The event log

`data/incidents.jsonl` is one JSON object per line, sorted by timestamp, with
every incident's events **interleaved** with every other incident's. One
incident's story is spread across the file.

| field | on | meaning |
|---|---|---|
| `ts` | all | ISO-8601 UTC |
| `incident_id` | all | e.g. `inc_0042` |
| `type` | all | see below |
| `engineer_id` | all | the responder the page went to |
| `service` | `alert_fired` | e.g. `checkout-api` |
| `severity` | `alert_fired` | `sev1` (worst) .. `sev4` |
| `to` | `escalated` | who it was escalated to |
| `text` | `chat` | one line from the incident channel |
| `postmortem` | `resolved` | free-text writeup, sometimes `null` |

Event types, in the order they normally happen:
`alert_fired` → `acked` → `chat`* → `escalated`? → `mitigated` → `resolved`

It is a real log, so it is untidy in the ordinary ways: a few incidents were
never acked, ~4% are still open at the end of the quarter, and ~9% of resolved
incidents have no postmortem. Decide what to do about that; don't crash.

## The text API

`enrichment.py` gives you an async client that grades an incident's writeup.
It is a fake, but it behaves like the real thing:

```python
from enrichment import EnrichmentClient

client = EnrichmentClient()
result = await client.analyze("inc_0042", "Root cause: connection-pool ...")
# {"incident_id": "inc_0042", "writeup_depth": 0.71, "action_items": 2, "chars": 148}

client.stats()   # {"calls": ..., "peak_in_flight": ..., "limit": 8, "wall_seconds": ...}
```

Two things about it: each call takes ~50-80ms, and it allows at most **8**
requests in flight at once. Go over and it raises, exactly like a 429.

## The golden set

`data/golden.json` is the SRE lead's own read on her team:

- `tiers` -- all 14 responders bucketed 1 (strongest) / 2 / 3
- `pairs` -- 24 head-to-head calls, `{"better": ..., "worse": ...}`

She is not infallible and a couple of those pairs are near-ties. Perfect
agreement is not the goal; knowing how far off you are, is.

## Milestones

Do them in order. Each one should leave you with a program that runs.

### 1 -- Read the log (~8 min)
Print, per engineer, how many events of each type they generated.

*Done when:* `python main.py` prints a 14-row table of per-engineer event counts.

### 2 -- Features and a leaderboard (~15 min)
Rebuild each incident's timeline from the interleaved stream, derive per-engineer
features from it, combine them into one score, and print the ranking.

Which features and which weights are your call -- be ready to defend both. Worth
thinking about: comparing a raw sev1 clock against a raw sev4 clock is not a fair
comparison, and neither is comparing someone's 58 incidents against someone
else's 16.

*Done when:* `python main.py` prints a leaderboard of all 14 engineers, ranked,
with their score and the features behind it.

### 3 -- Bring in the text (~15 min)
Run every incident's text through `EnrichmentClient` and fold the result into
your score. 450 calls at ~65ms each is ~30 seconds if you do them one at a time.
Do better than that without tripping the rate limit.

*Done when:* the enriched score is in the leaderboard, `client.stats()` shows
`peak_in_flight` at or under 8 with zero failures, and the enrichment step
finishes in a few seconds rather than half a minute.

### 4 -- Is the ranking any good? (~12 min)
Score your leaderboard against `data/golden.json`. Implement the metric
yourself -- pairwise agreement over the labelled pairs is the obvious one;
precision@k or NDCG against the tiers also works.

*Done when:* `python main.py` prints your ranking **and** an agreement number
underneath it.

If you get here with time left: what does ranking engineers by raw incident
count alone score on the same metric? That number is the reason this product
exists.

## Ground rules

- Google, read docs, read `enrichment.py`, and ask an AI **research** questions
  ("how does `asyncio.Semaphore` work?", "what's `itertools.groupby` do?").
- Do **not** paste the task into an AI and do not have one write the code.
- Say what you are about to do before you write it. Thinking out loud is
  half of what is being looked at here.
