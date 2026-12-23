# Independent attack 3 on Trial Promise Lock: report (22 December 2026)

## Verdict: FAIL

By the saved pass rules one wrong stored result fails. There is one fault (H1). It is on the **real contract**, and it came in
with the fix for G1. It is small and very rare, and in the two trials found it does not change the meaning. Nothing else
failed. Nothing was fixed.

| Count | |
|---|---|
| Transactions | 79: 2 register reads, 77 cases (51 real contract, 26 rehearsal), each sent once |
| Cases as expected | 72 of 77 |
| Cases not as expected | 5: A03, A04, B02, M1b (all H1); J5 (class c) |
| Undecided | 0. No validator disagreed |
| Easy controls | 16 of 16 correct |
| Model suggestions | 5 asked, 0 wrong, 0 undecided |

Plan and battery were saved before the first transaction, the addendum before its own. Everything is in `attack3-run.json`.
All trials are new except A19.

## (a) Wrong stored results on the real contract

**H1. The contract takes out backslashes that are the register's own.** Only the details of a measurement are Markdown. Names,
times and titles are plain text, but the contract "unescapes" them too. A backslash before a punctuation sign is lost.

| Case | Input | Stored | The register (reads P1 and P2) |
|---|---|---|---|
| A03 | `freeze("NCT07230015", ...)`, copy 6, measurements 2, 5, 7 | `Change in Balance Berg Balance Scale [ABBS] Score)`, `... for MS [BICAMS] Composite Score`, `... Steps [PDDS] Score)` | `... Scale \[ABBS] Score)`, `... for MS \[BICAMS] Composite Score`, `... Steps \[PDDS] Score)` |
| A04 | `freeze("NCT07105696", ...)`, copy 7, the only measurement | `... Exam (CORE) [Score range: 0-100; ...` | `... Exam (CORE) \[Score range: 0-100; ...` |
| B02 | `compare(6)`, comparison 4 | the new reading has the same three wrong names | as A03 |

- A03: `0x7d09f439334d7676b3c4715119604ad8d7bfec788144369ba476e212a28105ca` (picture: `attack3-page-copy6.png`)
- A04: `0xee9221bf7623af05dede7fcb3f20868fcde8661f7d17c1d055db1e35e5877a53`
- B02: `0x49eb9f490dcee237ad252312523f8fa255450ce42b3d4feb12235027323e412e`
- P1 (default form): `0xcb941430b01518cc94e364c2f9253800e9d28cbd2d2df98a28d92baa4d301a7b`.
  P2 (plain-text form): `0x1f91c7a399c3b96cde6faa46720618c8ba15ffb36d5dcc8bf328121365165142`
- **Why the backslash is the register's own:** the plain-text form, which has no Markdown, shows it too. The first measurement
  of the same trial holds `[MoCA]` without one. In the names, times and titles I read, 23,625 brackets and signs `<` `>` have
  no backslash; 4 have one, in these two trials.
- **How common:** 2 of 334,432 different trials without results. The saved records of the project hold none, so its tests
  cannot see it.
- **Consequence for comparisons:**
  - Local, with the real record of NCT07105696: when only this backslash is removed from the name, `compare` says **SAME**.
  - Rehearsal contract, M1b: the copy held exactly the register's own names of NCT07230015. Stored: main measurements
    **CHANGED**, although nothing differs. `0xb32a4a344cf1f2aa4994d55af4f67da74a1d56d9c9ccc145e376db979444dc45`
  - To be fair: on the real contract both readings lose the same sign, so B02 rightly says SAME.
- **What holds:** backslashes before letters stay (A05, A07, K23), and so do the register's own backslashes in the details (A06).

## (b) Contradicted claims

All from H1. No other sentence was contradicted.
- README: "code takes out the backslashes that Markdown puts before punctuation signs". It also takes out others. rules()
  `words` says the same.
- README: "Each one is its name, time and details. [...] Any other difference does, even one letter." rules() `compare`: "any
  other difference in the words does".
- Page: "The register's own words".

## (c) Points that contradict nothing (not counted)

- **J5:** the named person's reason in Greek letters was refused, because a reason needs a letter A to Z or a digit. Only the refusal
  says so, not README, rules() or the page. `0xf4e7643e043a65eee98a11cc9f8c8f694072014f9354e81d7c94f3a57848fd98`
- **A09:** when the register gives no number of participants, `-1` is stored. README and rules() do not explain it. The page
  says "not given".
- If a trial's number moves after a copy is made, the copy can never be compared again: the refusal says "use its current
  number", but `compare` takes no number (read in the code, not tried).
- Studio allows 30 reads a minute. A visitor who presses "Look up" and "Latest" many times sees "Loading…" for a while.

## The findings of attack 2

| | How seen |
|---|---|
| G1 | Fixed for the details: 34,489 texts of 19,840 trials in both of the service's forms, no letter differs except list marks (the documents name these). But the fix caused H1 |
| G2 | Fixed. The page shows both judgements of comparison 6 (J3, J4) |
| G3 | Fixed. J2, one invisible letter, was refused |
| G4 | Fixed. M3: another order of the list showed M2's suggestion at once, and a second question was refused |
| G5 | Fixed. A19: "the register does not accept this trial number" |
| G6 | Fixed in README and rules() |
| G7 | Fixed. The new page, opened on the earlier contract, shows the four sent events of NCT05258552 on its copy card |

Of attack 1, F1 holds (K11, K18, and all month-only dates among 7,358 clock records). F2 is the origin of G1 and H1.
The plan says 50 cases on the real contract; the battery holds 51.

## Undecided

None. K24 first failed before signing was accepted: Studio returned an error page. The account's count on chain equalled my 31
recorded transactions, checked twice, so it was sent once afterwards.

## What held

- **The clock.** All 23 live clock records were right: today's edge both ways, the exact last day, one day late, 29 February,
  month-only dates on every side, no date, results public with a planned date, delay requests, six sent events. The code also
  equals my own calculation on 7,358 real edge records.
- **Copies**, apart from H1: every item equals the register, with 99 and 96 measurements, repeats, no date, no number,
  188,814,085 participants, or codes in names. 101 measurements, moved, held-back, unknown and expanded-access entries,
  public results and wrong types were refused with the right reason.
- **Comparisons:** apart from H1 all 10 others were right, including one changed time among 84 and three wrong letters.
- **The model:** right on split words, a harmless rewording, a change from independent to investigator assessment, one time among 84,
  and another time point.
- **The page:** a whole change driven by its own buttons (compare, ask, judge) was right, with the reason shown as plain text. Look-ups
  pressed right after "Latest" stayed. No sideways scrolling on a phone.
- **Reads:** 69 stored records equal what was written or was there before. Live code of both contracts equals the bundle, live rules()
  equals the code, docs/ equals a new build, 119 of 119 project tests pass, 1,544 different saved records.

## How it was done

Trials were chosen with simulated calls of the probe contract, which send nothing (listed in `attack3-run.json`). Expected
results come from register records and an oracle written from the README and rules(), not from the contract's code. I could
not open the register's website itself; "the register" means its data service. The register read for X1 and X2 was a simulated call.
