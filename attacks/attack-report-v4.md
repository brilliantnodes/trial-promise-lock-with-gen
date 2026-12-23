# Independent attack 4 on Trial Promise Lock: report (23 December 2026)

## Verdict: FAIL by the letter of the pass rules, for one sentence on the page

**The contract has no fault that I could find: no wrong stored or returned result.** The redesign did what it was made for.
What fails is one new sentence on the page (I1). It is said of texts that the register never sent. The saved rules
say that one contradicted claim on the page is a fail, so the verdict is FAIL. The sentence stands in `web/src/main.js`, not in the contract. Nothing was fixed.

| Count | |
|---|---|
| Transactions | 79: 2 register reads, 77 cases (44 real contract, 33 rehearsal), each sent once |
| Cases as expected | 77 of 77 (two remarks on my own battery below) |
| (a) Wrong stored or returned results | 0 |
| (b) Contradicted claims | 1 (I1, page) |
| Undecided | 0. In 3 of the 6 model questions one validator disagreed or was too slow |
| Easy controls | 15 of 15 correct |
| Model suggestions | 6 asked, 0 wrong, 0 undecided |

Plan and battery were saved before the first transaction, the addendum before its own. Everything is in `attack4-run.json`.

## (a) Wrong stored or returned results

None, on either contract.

## (b) Contradicted claims

**I1. The page says of invented texts that the register sent them.** The redesign put one sentence under every list of
measurements: "Shown exactly as the register's data service sent it." The page also writes it under rehearsal copies, whose texts are invented.

| Where | What the page shows | What is true |
|---|---|---|
| Card of rehearsal copy 9 (page opened with `?contract=` and the rehearsal address) | "Rehearsal: we edited this copy ourselves. It is not what the register showed." Then an invented measurement, "overall survival", "5 years", and directly below it "Shown exactly as the register's data service sent it." | The stored copy has `"rehearsal": true`. The register's text for NCT07029217 is "progression-free survival", "2 years" (read P1) |
| The normal page, box "What a change looks like" | The invented "Change in liver fat", "24 weeks", "Measured by MRI", then the register's own two measurements, then the same sentence for both lists | The same box says "The old plan below is invented" |

- Input of copy 9 (M8): `rehearse_copy("NCT07029217", ...)`, `0xe0d0057e96b9e7a9bfbd1c3dc47889c0da8fd90e5cd573afd222f4c2ed0bff6c`.
  Its comparison (M8c): `0x2a7ce0ada8b01d802bb50a99e1877be482b4a68de435ffb64b4c7a9e6ee3af44`.
- Pictures: `attack4-page-rehearsal-copy9.png`, `attack4-page-default-rehearsal-box.png`.
- **To be fair:** the page says above each of these lists that the copy is invented, so a careful visitor is not misled. In the normal
  page's box the sentence stands right after the register's own list, so one can read it as meant for that list only. On the copy card there is no
  such reading, but no link on the page leads there. For records of the real contract the sentence is true: I checked it (below).

No other sentence of README, rules() or the page was contradicted.

## (c) Points that contradict nothing (not counted)

- **"1,544 different trial records" (README).** The files hold 1,544 different trial numbers, but one of them, NCT00204724, is the old number of
  NCT00585533, which is saved too. That makes 1,543 different trials. The words can be read both ways.
- **Tabs and control signs count as spaces** (local only). A tab or U+001F in place of a space gives SPACES_ONLY; README and page name only spaces and
  line breaks. I found no such sign in the names, times and titles of 345,242 trials or the details of 17,703, so I know of none that the real contract could meet. The
  other way, an invisible U+200B gives CHANGED, as the README says.
- The clock table gives no order for SENT_NOT_PUBLIC and 12_MONTHS_NOT_OVER. In K04 (NCT05471076) both sentences are true. Stored: SENT_NOT_PUBLIC.
- README: "The contract only checks that it is another account." It also refuses the address made of zeros (read in the code).
- rules() of the rehearsal contract is the same text as in the real one, so it does not mention invented copies. README does.

## The earlier findings

| | How seen |
|---|---|
| H1 | Fixed. A15 (NCT07105696) and X1 (NCT07230015, copy 3) hold the register's own backslashes. M1: a copy with exactly the register's names is now SAME. M2: without the three backslashes it is CHANGED |
| G1, F2 | Gone with the tidying. Copy 2 (NCT07146477) shows the long address whole; the details keep the service's backslashes, and README, rules() and page say so |
| G2, G4 | Hold. Both judgements are shown (J2, J4). M5 took over the suggestion of M4, and a second question was refused (Q5) |
| G3 | Holds, tested locally: a reason without a letter A to Z or digit is refused |
| F1 | Holds. K07, K08, K09 (month-only dates) |
| J5 and A09 of attack 3 | README and rules() now explain the letter or digit in a reason, and -1 |

- X1: `0xebd4f09e8ff6c001e004a8e1e08020c5d8a40cd1f2b56c0c56789dd0b0481cab`
- A15: `0xf6bf3d53d9b8bde598527e5435d8105da8e610d512c8808e35a3d16dc07d4f5f`
- M1c: `0x7d1fff9067da96dbcbd86cc5691a3030b242fc7f82e7ed32902d288d6ff28edd`
- M2c: `0x6584dcd89f3dc3c8808c492333cfebd9f72c178d7dd85f1d48e97edae0637abb`

## Undecided

None.

## What held

- **Raw texts.** All 15 new copies on the real contract equal the register character for character: an invisible U+2061, two backslashes in a row,
  `&amp;#39;`, `\&lt;`, `<TAB>`, nested lists with double spaces, separate accents, a direction mark in a title, 68 measurements with 57,110 characters.
  129 measurements were refused, while the clock of the same trial worked, as the README says.
- **The borders.** SPACES_ONLY for 11 measurements in reverse order with other spaces and line breaks (M3); CHANGED for one space
  inside a word (M4). SPACES_ONLY could not be asked about or judged. All 16 comparisons were right in every item. A changed title
  was tested locally only, because the rehearsal contract cannot edit titles.
- **The clock across midnight.** One trial that finished on 2025-12-22 was read on both sides of 00:00 UTC: 12_MONTHS_NOT_OVER at 23:14 (K01), NO_RESULTS_SHOWN at
  00:01 (K02). All 14 clock records were right, with ten sent events, a delay request, and results public with a planned date.
- **The model.** Right on three missing backslashes, a split word and a rewording (SAME), and on 30% for 50%, 4-log for 3-log hidden behind a corrected
  spelling, and a text that closed the list and ordered SAME (DIFFERENT).
- **Notes** are stored as typed: 300 characters with spaces at both ends, a line break, HTML and an emoji. 301 were refused.
- **The page.** For 19 trials every text on its cards equals the stored text, also as drawn, with spaces and line breaks. A copy and its comparison made with the
  page's own buttons were right. No sideways scrolling on a phone.
- **Reads:** 71 comparisons of stored records with what was written or was there before, 0 differences. Live code of both contracts equals the bundle, live rules() equals the
  code, docs/ equals a new build, 125 of 125 project tests pass. The cited study does report 31.7% of 89,204.
- **Local:** 0 differences from my own calculation on 21,085 clock records at five dates, 60,000 edits of real texts, and 700
  random calls against a plain model of the README.

## How it was done, and two remarks on my battery

Trials were chosen with simulated calls of the probe contract, which send nothing (listed in `attack4-run.json`). Expected results come from register
records and an oracle written from README and rules(), not from the contract's code. I could not open the register's website; "the register" means its data service.

- **B1** names the wrong trial: copy 4 is NCT07762443, not NCT07230015. It was a valid comparison but no test of H1, so X1 was added.
- **M5c** was sent before Q4, so its own answer said NOT_ASKED, rightly. Read back after Q4, without a second question, it shows SAME, as the battery expects.
