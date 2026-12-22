# Trial Promise Lock with Gen

**Did the trial keep its promise?** Before a medical trial ends, its team tells a public register what it will measure
and when it expects to finish. Those entries can be edited later. Trial Promise Lock stores what the register showed on
one day, and later records what is different.

Brilliant Nodes, December 2026. GenLayer Studio, test GEN only. Research, not medical or legal advice. No patient data.

Contract: `0x1049C174047AF321d04F5a46F12bf41b70B51b8c` · Rehearsal contract: `0xa65C570F9391e26fb4BC19fC6E8141361C4bD764`

## Why a copy is needed

On 22 December 2026 we read 250 trials with public results from ClinicalTrials.gov. In all 250, the names and times of
the registered main measurements were the same as in the posted results
([saved here](fixtures/plan-and-posted-results-2026-12-22.json.gz)). So once results are in, the current record alone
does not show whether the plan was different before. A study of 89,204 registered trials reports that 31.7% had changed
their main measurement ([source](https://pmc.ncbi.nlm.nih.gov/articles/PMC4032105/)).

The register's own site keeps a public history of each entry. This contract does not read it. What it adds is a copy
that the register does not hold, a comparison made by fixed rules that anyone can run, and the judgement of a named
person, all on one public record.

## What it does

| Call | What it stores | Who decides |
|---|---|---|
| `freeze(trial, person)` | A copy: main measurements, main finish date, number of participants, status. `person` is another account, which will judge changed main measurements | Code |
| `compare(copy_number)` | A new reading, and how it differs from the copy, item by item | Code |
| `results_clock(trial)` | Whether results were first sent within 12 months of the actual main finish date | Code |
| `ask_model(comparison_number)` | One suggestion when the main measurements changed: SAME, DIFFERENT or UNCLEAR. One for each pair of old and new wording, whatever the order of the list; if the model gives none of the three, nothing is stored | Model |
| `judge(comparison_number, judgement, note)` | WORDING_ONLY, REAL_CHANGE or CANNOT_TELL, with a reason, when the main measurements changed | Only the named person |

Stored copies, comparisons and clock records are never edited or deleted. The model's suggestion and the person's
judgement are stored apart and change none of them. The person can judge again; every judgement stays visible and the
last one is the current one.

Reads: `get_copy`, `get_comparison`, `get_clock`, `records_of(trial, kind, start, count)`, `recent(kind, start, count)`,
`totals`, `rules`. Lists are newest first, at most 10 at a time.

## How a comparison is decided

- **Main measurements:** SAME or CHANGED. Each one is its name, time and details. Runs of spaces, line breaks and the
  order of the list do not count. Any other difference does, even one letter.
- **Main finish date** (the register's "primary completion date"): SAME, LATER, EARLIER, ADDED, REMOVED, or
  SAME_MONTH_OTHER_FORM when one date gives only a month and the other fits inside it.
- **Participants:** SAME, MORE, FEWER, ADDED or REMOVED.
- **Status, title, and whether the date and the number are planned or actual:** SAME or CHANGED.

## The results clock

| Answer | When |
|---|---|
| SENT_WITHIN_12_MONTHS | Results are public and were first sent no later than the same day one year after the main finish date |
| SENT_LATER | Results are public and were first sent after that day |
| SENT_NOT_PUBLIC | Results are not public, but the register shows they were sent at least once |
| NO_RESULTS_SHOWN | That day has passed and the register shows no results and none sent |
| 12_MONTHS_NOT_OVER | That day has not passed |
| DATE_TOO_ROUGH | The register gives only a month, and not every day of that month gives the same answer |
| FINISH_DATE_NOT_SETTLED | The main finish date is missing, not marked as actual, or in the future |
| DATES_DO_NOT_FIT | Results are public and were first sent before the main finish date |
| TRIAL_WITHDRAWN | The register shows the trial as withdrawn |

TRIAL_WITHDRAWN and FINISH_DATE_NOT_SETTLED are checked first, in that order. 29 February counts as 28 February one
year later. All dates are UTC. A clock reading does not look at the plan. **A clock answer is not a legal finding.** Some trials need not report results, and some
may report later. If the register shows a request or certificate to report later, its date is stored as `delay_request`.

## How it reads

The contract builds one address from the typed trial number, on the register's own data service:
`https://clinicaltrials.gov/api/v2/studies/`. That service writes Markdown, so code takes out the
backslashes that Markdown puts before punctuation signs. List marks stay as the service gives them, and every run of
spaces and line breaks is made one space. A few entries hold codes such as `&gt;` in the register's own data; these
are kept as they are. Each validator reads it itself and agrees only if its whole result equals
the leader's. Decisions are by majority, so a result can be stored although a validator disagreed. Without a majority
nothing is stored and the call can be sent again.

Nothing is stored when the register cannot be read, does not know the number, answers with another number, does not accept the number, holds the
trial's details back, or gives a record in a form the contract does not know. The caller gets the reason. A page that
cannot be read never counts as "no results".

## Limits

- It says what the register showed when a call ran. It does not say that the register is right, that a trial is good or
  safe, or that anyone broke a rule.
- A copy shows the plan on the day it was made, not the first plan. `open_plan` says whether the register then still
  showed the main finish date as planned or missing, and the trial as not completed, terminated or withdrawn.
- A change made and undone between two readings is missed.
- Copies cannot be made once results are public, or when the register lists no main measurement. Plans with more than
  100 main measurements, or 60,000 characters in them, are refused.
- Whoever makes a copy chooses the person who judges. The contract only checks that it is another account.
- One source. If the register changes its format, readings are refused.

## The rehearsal contract

Real trials rarely change within a few days. To show a change live, `tools/rehearsal.py` builds the same contract with
one extra method, `rehearse_copy`, which puts invented edits into a copy and marks it `"rehearsal": true`. Comparing,
asking the model and judging are the same code, and they read the real register. The real contract has no such method.

## Files

- [contracts/trial_promise_lock.py](contracts/trial_promise_lock.py): the contract.
- [tests/](tests/): offline tests, including 1,544 different trial records saved from the register on 22 December 2026 in
  [fixtures/](fixtures/). Run `pip install genlayer-test==0.29.2 pytest`, then `pytest`.
- [web/](web/): the page.
- [tools/](tools/): Studio scripts (genlayer-py 0.19.2, in its own environment) and the page test.
- [runs/](runs/): recorded live runs.

Trial data comes from ClinicalTrials.gov, which does not endorse this tool.
