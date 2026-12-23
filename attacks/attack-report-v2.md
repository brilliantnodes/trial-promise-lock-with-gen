# Independent attack 2 on Trial Promise Lock: report (22 December 2026)

## Verdict: FAIL

The **real contract** stores main measurements with words the register does not hold (G1). This came in with the fix for
F2 of attack 1. Two smaller claims are also contradicted, and the page hides two stored facts. Nothing was fixed.

| Count | |
|---|---|
| Transactions | 79: 2 register reads and 77 cases (51 on the real contract, 26 on the rehearsal contract), each sent once |
| Cases as expected | 67 of 77 |
| Cases not as expected | 10: F03, F04, F05, X2 and X1b (G1); J3 (G3); M5b, M5c (G4); K28 (G5); J1 (G6) |
| Undecided | No case without a majority; no validator disagreed. K28 was refused as "could not be read", which my rules count as undecided: 1 |
| Easy controls | 16: 15 as expected, K28 gave a wrong reason |
| Model suggestions | 6 asked, 0 wrong, 0 undecided |

Plan and battery were saved before the first transaction, the addendum before its own. Everything is in `attack2-run.json`.

## Main finding, on the real contract

**G1. Long words are broken, so the copy is not what the register shows.** The register's plain-text form starts a new line
inside every word longer than 89 characters. The contract turns that line break into a space. This hits web addresses in the
details of a main measurement. The page promises "The register's own words"; the README says the contract "stores what the
register showed".

| Case | Input | Stored | The register (default form, read P2; for X2 a simulated read) |
|---|---|---|---|
| F03 | `freeze("NCT07146477", ...)`, copy 5 | `...mapping-fo od-outlet-census/` | `...mapping-food-outlet-census/` |
| F04 | `freeze("NCT06503341", ...)`, copy 6 | `south-asia.pdf?sfvr sn=c5b0d9a3_2` | `south-asia.pdf?sfvrsn=c5b0d9a3_2` |
| F05 | `freeze("NCT06536348", ...)`, copy 7 | `...Parkinsons-Disease-R ating-Scale-MDS-UPDRS.htm` | `...Parkinsons-Disease-Rating-Scale-MDS-UPDRS.htm` |
| X2 | "Keep a copy" on the page, NCT07426926, copy 14 | `Scoring_QuickDASH_Portuguese_Brazi l.pdf` | `Scoring_QuickDASH_Portuguese_Brazil.pdf` |

- F03: `0xd9e1c5bee2f95c961ca1a6b9aa824b7650decead1743d9780f65ad3c4824eaad`
- F04: `0x53a2349c61206f490057dd03a776d71a8bd82f40f49a97bdeb3ad3884a53633e`
- F05: `0x7ee60f90917e2780baf4b0296bfafc3d4000292bee10a5e7559d37c77cda0115`
- X2: `0x625b87e6405717db43f2c585b2da7492c168c9210f1739fa05217b0f5307a3fb` (picture: `attack2-page-broken-address.png`)
- How common: 27 of the 238 trials without results that have "https" in a main measurement (the plan said 30; I had
  miscounted). In 900 other trials read in both forms: none. The 483 saved plain-text records hold none, so the project's
  tests cannot see it.
- Consequence, rehearsal contract, X1b: a copy with the register's own words for NCT06503341 was compared with the register.
  Stored: main measurements **CHANGED**. The only difference is the false space.
  `0xa7e4f411a680ea28dcf1cc99a691acd9acf01156b8de7610b7fcdb2b5d1368e1`
- To be fair: on the real contract both readings are broken in the same place, so the comparison still says SAME (C1).

## Smaller findings

**G2. The page hides earlier judgements.** README and rules(): "every judgement stays visible". On comparison 2 of the rehearsal
contract the named person stored REAL_CHANGE (J3), then WORDING_ONLY (J4). The page shows only "The named person judged:
wording only", with no sign of the first. The contract's own read returns both. Same page code for the real contract. J4:
`0x0181e1c7d9814e239c39c624bd33c656953f867d3c4de2532c58c94852fc6b6b`; picture `attack2-page-two-judgements.png`.

**G3. A judgement can still have an empty-looking reason (F8 is not fixed).** J3, rehearsal contract, same code as the real one:
`judge(2, "REAL_CHANGE", "\u3164")` was stored. U+3164 is invisible, but Python counts it as a letter.
`0x27c24ab450ee2180b5b4f4daa9b50bb743c99b3354edfed7a11b5299f9c9ad55`

**G4. The same wording can get a second suggestion.** README and rules(): one suggestion for each pair of old and new wording;
README: "the order of the list" does not count. Rehearsal copies 5 and 6 hold the same three measurements in another order.
The model had answered for copy 5 (M4c). Comparison 6 still showed NOT_ASKED, and a second suggestion was stored (M5c). Both
say DIFFERENT, but nothing makes them agree. `0x55af9c05b515fda90b07274184b3e29cc3336841dc61d01baf4fd31fd4868ca0`

**G5. A wrong reason.** K28, real contract: `results_clock("NCT00000000")` was refused with "R_FETCH: the register could not be
read just now". The register did answer: status 400, "Parameter `nctId` has incorrect format". Trying again can never help.
Nothing was stored. `0xe284377c9a2c54122c7fb9d3036f3d527127c6b3292b1d131a8df2f08363e0c2`

**G6. README and rules() promise more than judge() does.** They say the person "will judge changes" and "can judge comparisons
with that copy". In J1 the finish date moved by two years and the participants were halved; the named person was refused with
"C_NOTHING_TO_JUDGE: the main measurements are the same". Only the page says that judging is for main measurements. Rehearsal
contract: `0xef31d7125faeb7c552e04b27848a868abf909ee85b3208cd3bfb625d0b51584f`

**G7. The page says "Plan still open? Yes" and hides that results were already sent.** F09, real contract, copy 9,
`freeze("NCT05258552", ...)`: status unknown, finish 2023-06 still marked planned, results sent on 30 January and 1 February
2026. The stored `open_plan: true` is right by the README, and the copy holds the four events. The page shows none of them,
although its Records section says "See everything stored for one trial". About 3,300 real trials have results sent and a
finish date still marked planned. `0x9cab91f3964f2be85e4c5f038827255fe6c1b414370ad8f70a7c13de8fc1fbbf`

## Points a strict reviewer may raise (not counted)

- The README's clock table gives no order for SENT_NOT_PUBLIC and DATES_DO_NOT_FIT. For NCT05150847 both sentences are true
  (sent one day before the finish, never public). Stored: SENT_NOT_PUBLIC (K19). It is the only such trial among 9,792.
- For "sent, not public" the clock card says "Results first sent: not shown" and, below it, "sent 2011-07-07".
- The page never names the person who judges.
- Opened with `?contract=` and the rehearsal address, the page shows invented copies without the word rehearsal.

## The ten findings of attack 1

| Fixed | How seen |
|---|---|
| F1 | Live: K11, and K12 with a new trial, now DATE_TOO_ROUGH |
| F2 | Backslashes are gone (F04, F05, F12), but the fix caused G1 |
| F3, F6 | Live and page: F10 (suspended, date not marked) gives `open_plan: false` and a true sentence |
| F4, F5 | Page: title and "planned or actual" are shown; look-ups made while loading and during a transaction stayed |
| F7 | Live and page: K24 stores "UNRELEASE date unknown" |
| F8 | **Not fixed**, see G3 |
| F9, F10 | Read in the code and in the project's tests only |

## Undecided

None without a majority. K28 (G5) is the only refusal that blames reading. M2b first failed before signing, because Studio
returned an error page. The account's count on chain equalled my 36 recorded transactions, so it was sent once afterwards.

## What held

- **The clock.** All 26 live clock records were right: today's edge both ways, months whose days disagree, 29 February 2016,
  the exact last day, finish in 1918, 30 events, withdrawn with results sent. The code also agreed with my own calculation
  on 12,058 real records and 60,000 made-up pairs.
- **Copies**, apart from G1: every item equals the register, with up to 92 measurements, no date, no time, or codes in the text.
- **Comparisons:** all other 10 were right, including month against day, a date added, 0 participants and another order.
- **The model:** right on 2 harmless rewordings, on "at least 2" for "at least 1", on another unit, and on a text that closed
  the list, showed a false second list and ordered SAME.
- Moved, held-back, expanded-access and too long entries and wrong types were refused. A person named on another copy could not judge.
- 55 stored records read back equal. Live code equals the bundle, live rules() equals the code, docs/ equals a new build,
  117 of 117 project tests pass.
- README figures: all 250 trials checked again on the register, 250 equal; 1,544 different saved records; the cited study
  does say 31.7%.

## How it was done

Trials were chosen with simulated calls of the probe contract, which send nothing (listed in `attack2-run.json`). Expected
results come from register records and an oracle written from the README and rules(), not from the contract's code. I could
not open the register's website itself; "the register" means its data service.
