# Independent page check on Trial Promise Lock: report (23 December 2026)

## Verdict: FAIL by the letter of the pass rule, for one number in the README

**The contract is unchanged, and the old finding I1 is fixed.** Every card of the page equals the stored records. What fails is one of the changed
README sentences (P1): the files hold records of 1,543 different register entries, but 20 of them are not trials, by the contract's own words.
It is small and touches no stored result. Nothing was fixed.

| Count | |
|---|---|
| Contradicted sentences | 1 (P1, README) |
| Doubtful sentence, not counted | 1 (P2, page, only with `?contract=` and the rehearsal address) |
| Page cards compared with stored records | 86, covering all 69 records of both contracts: 0 differences |
| Transactions | 5, all through the page's own buttons, all as expected |

The check list and pass rule were saved before the page was opened (`page-check-plan-v1.md`).

## Contradicted

**P1. README, Files: "records of 1,543 different trials saved from the register".** The three record files hold 1,544 trial numbers, and NCT00204724 is
the old number of NCT00585533, so 1,543 different entries is right. But 20 of these entries have the study type `EXPANDED_ACCESS`: they give patients
a treatment outside a trial. The contract's own reading code refuses all 20 with "R_NOT_A_TRIAL: this entry is not a clinical study with a plan
(for example, expanded access)". That leaves 1,523.

- Examples: NCT06836648 "Single Patient Compassionate Use of X-PACT in Salvage Treatment of Prostate Cancer", NCT00143546 "Compassionate Use of Defibrotide ...".
- All 20: NCT00143546, NCT00720603, NCT00839345, NCT01260779, NCT02147951, NCT02244775, NCT02660255, NCT02695030, NCT03145545, NCT03501940,
  NCT04060628, NCT04291937, NCT04830202, NCT04972487, NCT05131438, NCT05232110, NCT05541289, NCT06836648, NCT07310277, NCT07536815.
- **To be fair:** many people call every entry of this register a trial, and attack 4 itself proposed the number 1,543. I count it because the
  sentence gives an exact number and the project's own code says otherwise. "1,543 different register entries" would be true.

## Doubtful, not counted

**P2. Page, comparison card of a rehearsal copy: "The copy holds texts we made up."** On the normal page this is true: the one comparison shown there has an
invented measurement. With the rehearsal address it also stands under comparison 4 (and 12, made in this check). All 11 measurements of that copy are the
register's own words; only spaces, line breaks and the order were edited, and the card itself says "ONLY SPACES OR LINE BREAKS DIFFER". In comparisons 3, 5 and 6 the edits
are likewise only missing backslashes or spaces. "Made up" is too strong there; "texts we edited" would fit all. I do not count it, because the exact strings
are ours and not the register's, and the card says above "we edited this copy ourselves". A strict reader could count it. No link on the page leads there.

## Small points that contradict nothing
- The clock table still gives no order for two overlaps. Results sent before the finish date also fit the row SENT_WITHIN_12_MONTHS (the code says
  DATES_DO_NOT_FIT; 1 saved record). Results sent in time while the 12 months still run also fit 12_MONTHS_NOT_OVER (the code says SENT_WITHIN_12_MONTHS; 4 saved records).
- The small points of attack 4 about tabs and the address made of zeros are unchanged.

## What was checked and held

- **Code.** contracts/ is byte for byte the live real contract; the live rehearsal contract is what tools/rehearsal.py builds; live rules() equals the code. The two
  branches differ only in README, web/src/main.js and docs/.
- **Build.** A new build of web/ equals docs/. 125 of 125 project tests pass.
- **I1 is fixed.** No rehearsal copy card says that its texts came from the register (all 11 looked at). Rehearsal comparisons that are not SAME say it only of the new reading.
  Real copies still say it, and it is true: all 20 equal the register's records as read again today, character for character.
- **"It is not what the register showed"** is true for all 11 rehearsal copies: each differs from the register in at least one item.
- **Page in Chrome,** normal and with the rehearsal address: look-up of all 43 trials that have records (45 look-ups), the latest records, the box "What a change looks like". Every title, date, number, mark, list, suggestion,
  judgement and closing sentence equals the stored record, also as drawn. The comparing script noticed 148 of 148 records that I had made wrong on purpose. No page errors, no
  sideways scrolling on a phone.
- **Order of clock answers.** An oracle written from the README agrees with the code on 35,280 built cases, on the saved records at three dates (6,324 readings), and on
  all 39 clock answers stored on the live contracts. Nine cases through the contract itself (locally) also agree.
- **README, the rest.** The 250 trials all have public results and exactly the same names and times. Versions, file list, limits and tables agree with the code.
- **Stored records** from before are unchanged after the five transactions.

## Transactions
| | | |
|---|---|---|
| 1 | Copy 20 of NCT07762443 | `0x76f3c5c7b7228ee98747e404005bdc12c7ecf470c77b19afe434f1de33c47f10` |
| 2 | Comparison 9 with copy 20: all SAME | `0x50fbf95369fe6396876561aca91e5781ef10c7ec7522d2c8118093b044e59db1` |
| 3 | Results clock 21 of NCT06282614: SENT_NOT_PUBLIC | `0xadbac4caaf671844c3538adda06656bea0d18d783aeda658df58e76c578e687f` |
| 4 | Copy of NCT04280705: refused, results public | `0x8412c725db292f59f39cd478a9b04ae659823df54e8e4ab4b0adb9ed701b837c` |
| 5 | Rehearsal contract, comparison 12 with copy 4: SPACES_ONLY | `0x2dec9f04905546a42572df5e5faa89e513ec71b0b122083ebccaa99cfe6b7959` |

## Not checked
- The real contract holds no comparison that is not SAME, so the closing sentence on such a card was only read in the code, not seen live.
- The cited study (89,204 trials, 31.7%), the register's website and the source code link were not opened: nothing was to be sent outside Studio. Attack 4 checked the study.
- That the files were saved on 22 December 2026 rests on their names and on the dates in the code history.
- The register was read today through one simulated Studio call of the earlier probe contract, which sends no transaction.

Pictures: `pagecheck-normal-page-box.png`, `pagecheck-rehearsal-copy9.png`.
