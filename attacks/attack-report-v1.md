# Independent attack 1 on Trial Promise Lock: report (22 December 2026)

## Verdict: FAIL

By the saved pass rules, one contradicted claim or one wrong stored result is a fail. On the **real contract** there are
two kinds of wrong stored result (F1, F2) and three false or misleading displays on the page (F3 to F5). Nothing was
fixed.

| Count | |
|---|---|
| Transactions | 80: 8 register reads, 72 cases (38 real contract, 34 rehearsal), each sent once |
| Cases as expected | 65 of 72 (one of them, A8, was no use as a test) |
| Cases not as expected | 7: A1, A2 (F1); R03, R04 (F2); K13 (F7); J5 (F8); N2b (F9, rehearsal only) |
| Undecided cases | 0 |
| Easy controls | 19 of 19 decided. 18 fully right; R03 has the F2 text fault |
| Model suggestions | 7 asked, 0 wrong, 0 undecided |

Plan, battery and addendum were saved before the first transaction they cover. All transactions and stored values are
in `attack1-run.json`.

## Findings on the real contract and the page

**F1. The clock decides a month-only date although the days disagree.** rules() says: "A date with only a month is
decided only when every day of that month gives the same answer." README: DATE_TOO_ROUGH when "the answer depends on the
day". The code does not check this when results were sent inside the finish month.

| Case | Input | Register | Stored | By the published rule |
|---|---|---|---|---|
| A1 | `results_clock("NCT01447433")` | finish 2012-01 (actual), results first sent 2012-01-03 | SENT_WITHIN_12_MONTHS (clock 23) | DATE_TOO_ROUGH. Days 1-3 give that answer; days 4-31 give DATES_DO_NOT_FIT |
| A2 | `results_clock("NCT02296307")` | finish 2026-12 (actual), no results | 12_MONTHS_NOT_OVER (clock 24) | DATE_TOO_ROUGH. Days 23-31 are in the future: FINISH_DATE_NOT_SETTLED |

- A1: `0x404e37653cf9b7551c85c94e862c020e3f398f50341ce39ccaa1219818624cf8`
- A2: `0x2ec14e2d692b7093fe4c6f5cb3261084126f54d8f34b8ee583c4b59312299f5d`
- Not rare: read Q2 found 66 real trials of 2010-2012 with results sent in their finish month. For 61 of them the days
  disagree.
- A1 is the strong one. For A2 one can argue that "12 months not over" is true on any day.
- The project's own test list expects the A1 behaviour (finish 2024-03, sent 2024-03-10), so tests and rules() disagree.
- On 100,145 made-up cases, month-only dates of this kind were the only place where the clock differed from the rules.

**F2. Copies are not "word for word" what the register showed.** The page promises "What the register showed, word for
word". The data service puts backslashes before some characters, and the contract stores them.

| Case | Input | Stored | The register's words (read Q6, and Q10) |
|---|---|---|---|
| R04 | `freeze("NCT03952533", ...)` | `Rate of cervical length \< 25mm at the TVS exam` (copy 6) | `Rate of cervical length < 25mm at the TVS exam` |
| R03 | `freeze("NCT07613333", ...)` | `MVPA is \> 760 counts/min` (copy 5) | `MVPA is > 760 counts/min` |

- R04: `0x23e586bb4fba8df78e9775825581f8739b504280c2b7b8a878a0e0ec806b04ff`
- R03: `0x28000dab7dc8fc0356e972b50ddcce8814fcea5fdf0c06e70bc809750f6cfa3c`
- 49 of the 617 saved full records have such backslashes. Every visitor sees one in the page's own example:
  `Measured using \[11C\]palmitate`.
- The same address with `markupFormat=legacy` returned the text without them.

**F3. The page says a recruiting trial is "finished or stopped".** Copy 7, `freeze("NCT06787014", ...)`: status
RECRUITING, finish date actual. The stored `open_plan: false` is right by the README. The card shows "Status: recruiting"
and "Plan still open? No: the register already showed the trial as finished or stopped". 35 of the 1,372 saved
trials have no results, an actual finish date and an open or unknown status. Transaction
`0x8446c4856e82eeae20a9fa0963e5470a79656e8fb71223a847455c28fb888947`.

**F4. The page hides two stored changes.** `finish_type` and `title` are stored as SAME or CHANGED but never shown.
Comparison 7 of the rehearsal contract stores `finish_type: CHANGED`; the page shows "2027-07-31 (actual) | 2027-07-31
(planned) | SAME". Transaction `0x8e1ba66464a31bc873c5725a5552a260102c8a339ea8a8cf39af1c60dffc035b`.

**F5. A look-up can show other trials' records.** A script looked up NCT06787014 right after the page opened, while it still
loaded its latest records. The list ended, and stayed, with the latest records of nine trials under that number. It
happened without any slowing, and again with one read answered 12 seconds late. The same code also replaces the list after every sent transaction.

**F6. `open_plan` is true for dates that are neither planned nor missing.** README and rules() say "planned or missing".
The code only checks "not actual". Shown by running the contract's code on real register records, not live: the live try
(A8, NCT01468129) was refused because that trial lists no measurement. 12 of 50 such trials read would give true, for
example NCT01213277 (suspended, finish 2011-05, not marked) and NCT00368680 (unknown, 2008-04, not marked).

**F7. An unknown date is stored as a blank.** K13, `results_clock("NCT00197821")`: the register marks one event "date
unknown"; stored is `"UNRELEASE "`, and the page shows "taken back , sent 2014-05-23". The clock answer is right.
Transaction `0x2bccb5490139e24a241bf92e4381bed8bb79d20d22b8d36f0675c4a3c4b725d6`.

## Smaller findings

- **F8. A judgement can have an empty-looking reason.** J5: the named person sent a note of two invisible characters
  (U+200B). It was stored, although "a reason of 1 to 300 characters is required". Rehearsal contract, same code as the
  real one. Transaction `0x80641e3709688e0b510e55ae90856becda93d639422656962c8037fa17cda12e`.
- **F9. Rehearsal contract only.** N2: a rehearsal copy that differs only in double spaces was stored as CHANGED; the
  rules say spaces do not count. `rehearse_copy` does not tidy spaces; `freeze` does, so the real contract is not
  affected. Transaction `0x8c0bd50a33e066817483313cce16780e29740a41d5267e0940346763c180545d`.
- **F10. Local only.** If the model cannot be reached, UNCLEAR is stored as the model's suggestion, and a second try is
  refused with "the model already answered". Not seen live.

## Points a strict reviewer may raise (not counted)

- "Why a copy is needed" says the current record cannot show an earlier plan. It does not mention that the register keeps
  a public history of each record. The study the README cites says that changes to the primary outcome "are documented".
  From general knowledge that is the site's Record History tab; I could not open the site to check it.
- The cited study gives two numbers: 28,129 in its results section (as in the README) and 28229 in its abstract. 31.7%
  goes with neither exactly (31.5% and 31.6%).
- Line breaks and special spaces are ignored too; README and page name only spaces.
- The README does not say that plans with more than 100 measurements or about 60,000 characters are refused. The clock is
  then refused as well, though it does not need them.
- I could not check the README's "250 of 250" result: its data is not in the repository.

## Undecided

None of the 72 cases. One model question (M3c) had one vote against. Outside the contract, register-side read Q7 ended
without a majority and was replaced by Q8, a static file of the same study.

## What held

- Live code of both contracts equals the bundle; live rules() equals the code; the saved files hold 1,372
  different records, as the README says; 110 of 110 project tests pass.
- Every clock answer except F1: exact last day, one day late, 29 February both ways, today's edge (finish 21 and 22
  December 2025), month-only dates, sent before the finish, missing date, withdrawn, delay request, 16 sent events.
- Apart from F1, F2 and F7, every stored item equals the register's record. All 12 other comparisons were right,
  including swapped times, a repeated measurement, one added among 16, a new order, and dates added, removed or month only.
- The model was right on 2 harmless and 5 real changes, including text that ordered it to answer SAME.
- Only the named person could judge; the first judgement stayed after the second. Wrong types and formats were refused.
- 81 reads equal what was written. Records from before the attack did not change.

## How it was done, and two remarks

- Expected results came from register records read through the probe contract and an oracle written from the README and
  rules(), not from the contract's code.
- R08 first failed before signing: Studio returned an error page for the account number. The account's count on chain
  showed nothing had gone out, so it was sent once afterwards.
- Two extra register reads (Q9, Q10) were simulated calls of the probe contract, not transactions.
