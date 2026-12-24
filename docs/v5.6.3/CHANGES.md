# What is new in v5.6.3

v5.6.3 adds text and changes no older page. Three decision anchors that appeared twice in chapter 40 get an ending of their own, so that every link has one target.

| Pages | Addition | What it asks for |
| --- | --- | --- |
| 37c | Charter overview | Nothing new. It explains CORE-101 to CORE-103 together |
| After it | CORE-102, Temporal Standing, TS-01 to TS-08 | The last receiver checks whether the permission still supports the act |
| After that | CORE-103, evidence and reliance, ER-01 to ER-08 | Say what was observed, what is assumed and what is open before relying on it |
| After 39a | Participant choice, UNC-01 to UNC-12 | Agree on the procedure, the exposure and the way out before accepting |
| After 42b | Decisions on placement | How the new rules meet the existing pages |
| After 395 | Private review, RV-01 to RV-06 | Fix how much a reviewer may see and how a panel is chosen |
| After 438a | Partitions, REC-01 to REC-10 | What survives when separated histories meet again |
| After 553a | The rules in 28 interactions, and the evidence so far | Reference |
| After 558a | Test cases TS-T, TS-Q and ER-T | Needed for a claim of conformance |
| After 748d | Sources | What each source shows and where WWAA goes further |

## For implementers

- **Nothing changes for contracts already accepted.** They keep their edition, their receipts and their meaning.
- **No new wire field, signature or message.** The rules work on existing records. A local note is enough for a node run by one person.
- **Whom the new rules bind.** In this proposed edition a claim of CORE-101 includes CORE-102 and TS-01 to TS-04. CORE-103 applies to every reliance that a consequential decision uses. Each document has a table with the exceptions.
- **A claim of conformance names what was tested**, with versions, failures covered and limits.
- **The Python SDK has optional checks** for effects and standing. They are off unless you turn them on. Reliance is shown by [a separate model](../../composition/reliance.py). None of them protects against an operator who falsifies its own records.
- **Economics.** Epoch 0, supply, rates and reserves are unchanged. The liquidity observer only reads.

## Differences in reading

[Findings and corrections](../../composition/REVIEW-2026-12-23.md) lists each sentence that was corrected during the review, with its reason. Three duties of CORE-103 that its branch wrote in lower case are a MUST here: where a disclosure budget applies, an owner counts the overlapping disclosures that it knows of (ER-07). When an adequate challenge is impossible, it withholds the affected automatic adverse decision (ER-07). After a correction it reassesses its own dependent uses at the next consequential step (ER-08). The folder of each proposal keeps the text alone. The [review copy of CORE-103](../proposals/evidence-reliance/WWAA-CORE-103-review.md) remains as the record of that branch.
