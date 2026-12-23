# Attacks on the live contracts

Independent agents that did not build the contract attacked it on GenLayer Studio, 22 and 23 December 2026. Each saved its
plan, its expected results and its pass rules before the first transaction, and sent each case once. One wrong stored result
or one false sentence was a fail.

| Attack | Cases as expected | Undecided | Verdict | Main faults found |
|---|---|---|---|---|
| [1](attacks/attack-report-v1.md) | 65 of 72 | 0 | Fail | Month-only dates decided too easily; extra backslashes in stored texts |
| [2](attacks/attack-report-v2.md) | 67 of 77 | 1 | Fail | Long web addresses got a space inside |
| [3](attacks/attack-report-v3.md) | 72 of 77 | 0 | Fail | A backslash that is the register's own was dropped from names, in 2 of 334,432 trials |
| [4](attacks/attack-report-v4.md) | 77 of 77 | 0 | Contract clean. Fail for the page | One sentence on the page called our edited rehearsal texts the register's own |

After attacks 1 and 2 the faults were repaired. After attack 3 the part that had failed each time, tidying the register's
text, was taken out: texts are now stored exactly as they are sent. After attack 4 only wording on the page and in the
README changed. The contract is the one attack 4 tested.

A last [independent check of the page and README](attacks/page-check-report-v1.md) confirmed that the fault of attack 4 is
gone. It failed one number in the README ("different trials", now "different register entries") and doubted one phrase on
the page ("made up", now "edited"). Both were corrected afterwards.

In the four attacks the model was asked for 24 suggestions. None was wrong.
