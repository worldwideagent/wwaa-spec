# First examination, before any correction

These are the first results. They are kept as they came out. Nothing was corrected before they were written.

| Item | State |
| --- | --- |
| Text | CORE-104 at commit `8ca5682532209a8e01df421c9897cc2ad97d373a` of this repository |
| Suite | 373 cases, as in the commit that adds this file |
| Python program | SDK commit `bf867c81294f541ebd15d1507a0dda5fe8ea7c7c`, unchanged |
| Go program | the frozen first version, commit "Freeze the first independent Go implementation before any comparison" in the SDK repository |

| File | What ran |
| --- | --- |
| `python-alone.json` | The Python program alone |
| `python-and-go-run-1.json` | Both programs in all four directions of signing and reading |
| `python-and-go-run-2.json` | The same after two mistakes in the Go adapter of the examiner were corrected (`SIG-012`: several keys for one issuer. `EVD-037`: an empty list was left out of the answer). The library of the Go program is the same in both runs |

Result of run 2, counted once for each program where the direction makes no difference:

| Finding | Python at bf867c8 | Go, first version |
| --- | --- | --- |
| Candidates found, 104 searches that both programs support | the same as Go in all 104 | the same as Python in all 104 |
| An answer says whether it is complete | never. All 55 failed searches come from this. It is also the difference that the runner reports for all 208 failed hand-overs | yes, but one unrelated conflict makes it incomplete (`DIR-014`) |
| A signed record in another JSON layout | refused (`SIG-011`, `SIG-047`) | accepted |
| Payment not yet mature | hides the useful work (`EVD-019`) | counts the useful work |
| Record without a `profile` | `MALFORMED` | `UNSUPPORTED` (`OFF-021`, `OFF-154`) |
| Money above 9007199254740991 in one row | refused | the row counts as useful, the payment is withheld (`EVD-043`) |
| Correction of an unknown revision, or a loop | the unit counts as unknown | the whole question stays unresolved, because the adapter of the examiner had to order the rows (`EVD-013`, `EVD-014`) |

50 cases were marked open, because the text allowed more than one reading. The programs differ in 20 of them, in three only because one answer does not say whether it is complete. The corrected text settles all of them. See [the discrepancies](../CROSS-IMPLEMENTATION-DISCREPANCIES.md) and [the register of ambiguities](../SPECIFICATION-AMBIGUITY-REGISTER.md).
