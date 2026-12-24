# Register of ambiguities in CORE-104

Two outside builders had to write a program from the text of CORE-104 alone, as it was at commit `8ca5682532209a8e01df421c9897cc2ad97d373a`. Wherever the text did not decide what a program has to do, they wrote an entry. This register shows every entry and what became of it.

The [full entries](https://github.com/worldwideagent/wwaa/blob/integration/core-104-independent-conformance/implementations/go/AMBIGUITIES.md) hold, for each number, the exact sentence with file and line, what stays undefined, the possible readings, the effect between two programs, the provisional choice and the clarification asked for. They were written before any comparison. The Python program was not used to answer any of them. Where the corrected text follows the Python program, the reason is stated in the column "Decision".

Result: 39 entries. 33 are settled by an exact rule in the text. 6 are settled by saying who decides, because this profile does not own the question (AMB-003, 010, 021, 026, 031, 033). None is open for version 0.1. Section 5 of the [profile](../../../../docs/proposals/service-discovery/PROFILE.md) lists what a later version could do better.

## Entries of the builders

P is [PROFILE.md](../../../../docs/proposals/service-discovery/PROFILE.md), R is the [README of CORE-104](../../../../docs/proposals/service-discovery/README.md), C is [CONFORMANCE.md](../../../../docs/proposals/service-discovery/CONFORMANCE.md). "Cases" are cases of the suite that fail when a program chooses another reading.

| Entry | Not defined | Two programs could | Decision | Settled in | Cases |
| --- | --- | --- | --- | --- | --- |
| AMB-001 | Which canonical JSON | never verify each other's signatures | RFC 8785 in UTF-8. Bad UTF-8, duplicate names at any depth and trailing data are refused | P 2, Canonical form | `CAN-001` to `CAN-024` |
| AMB-002 | Exact bytes that are signed, encoding of the signature | the same | `profile`, one zero byte, canonical body, no line end. The authentication profile fixes the text encoding | P 2, Canonical form | `SIG-001` to `SIG-003`, `SIG-042` |
| AMB-003 | How a key is bound, when it is asked for | accept a key that another reader does not bind to the issuer | An outside authentication profile binds it. A valid signature by an unbound key is worth nothing. Ask again at each use | P 2, Canonical form | `SIG-012`, `SIG-043` to `SIG-046`, `DIR-083` |
| AMB-004 | Depth of "extra fields", what a credential in a URL is | accept or refuse `?token=1` | Body, withdrawal and rail are closed. The endpoint has no query, fragment, user part or backslash | P 2, Fields | `OFF-130` to `OFF-133`, `OFF-140` to `OFF-143`, `OFF-153`, `OFF-173`, `OFF-174` |
| AMB-005 | Range of integers, form of a number, "printable" | read `1.0`, 2^60 or a space differently | Digits only, 0 to 9007199254740991. Text is U+0021 to U+007E, compared by bytes | P 2, Fields | `CAN-009` to `CAN-013`, `OFF-100` to `OFF-102` |
| AMB-006 | What makes two rails equal, what the cap counts | accept a seventeenth rail that repeats another | Five members identify a rail. No two are equal. The cap counts the list | P 2, Fields | `OFF-124`, `OFF-125` |
| AMB-007 | Rails of an adapter, spelling of the reconcile operation | refuse the published example | An adapter follows the rules of a service. The names are `status` and `reconcile` | P 2, Fields | `OFF-056` to `OFF-058` |
| AMB-008 | Whether roles, transports and effects are closed lists | admit an offer that others refuse | Closed lists, one effect for settlement | P 2, Fields | `OFF-008`, `OFF-011` to `OFF-016` |
| AMB-009 | Whether `sponsored` can be left out | show paid placement as free | Every member is required. No defaults | P 2, Fields | `OFF-021` to `OFF-035`, `OFF-046` |
| AMB-010 | What a bare `sponsored` flag means beside NET-013 | rank it, hide it or refuse it | It is a label. It does not replace the disclosure and is no sign of quality | P 2, Fields | `DIR-047` to `DIR-050`, `DIR-067` to `DIR-069` |
| AMB-011 | Step of the sequence, the second of expiry, clock differences | serve an offer at the second of expiry | Any higher number. Expiry is exclusive. No tolerance. A key change does not restart the sequence | P 2, Fields | `DIR-005`, `DIR-083`, `OFF-098` |
| AMB-012 | Whether a withdrawal can come first | reject a feed that starts with one | Exactly seven members, valid without an earlier offer, no expiry | P 2, Updates | `OFF-147`, `DIR-016`, `DIR-084` |
| AMB-013 | Handling of a conflict and of a newer record that cannot be used | offer a withdrawn or replaced service. This was the most dangerous gap | Five steps for each record that arrives. An authentic newer record always suppresses the older one | P 2, Updates | `DIR-010` to `DIR-013`, `DIR-017` to `DIR-021`, `DIR-070` to `DIR-073`, `DIR-088` |
| AMB-014 | What may be dropped when space runs out | bring back an old offer after cleaning up | Never drop a held sequence or a conflict. Refuse new keys and say that the answer is incomplete | P 2, Updates | `DIR-022` to `DIR-025`, `DIR-088` for the restart. A full store is left to own tests |
| AMB-015 | Whether a manifest without offers is an error | fail or report "nothing" for the same answer | A manifest without a catalog offers nothing and is no error | P 1 | outside the suite, own tests of both programs |
| AMB-016 | Which addresses may be read | contact origins nobody named | One path. No redirect. Others need permission | P 1 | outside the suite, own tests of both programs |
| AMB-017 | Form of a delegation, proof that a copy is intact | treat a copy signed by a directory as the origin | Only the signature of the issuer counts. No delegation in this version | P 1 | `SIG-013` to `SIG-037` |
| AMB-018 | Which parts of a need are mandatory, what `scope` is compared with | drop a requirement silently | Role, capability and audience are mandatory. A requirement that cannot be checked makes the result unresolved | P 3, step 1 | `DIR-065`, `DIR-086` |
| AMB-019 | Whether a caller has to name accepted operators | match or not match the same pair | No name means no restriction, and the answer says so. The caller accepts the operator by name before a commitment. The old text allowed both. This reading was chosen because a search is no commitment | P 3, step 3 | `DIR-001`, `DIR-033`, `DIR-034` |
| AMB-020 | Whether silence about payment admits a free offer | show or hide free services | Silence admits it. A need that names an asset, rail, operation or operator does not | P 3, step 4 | `DIR-040` to `DIR-046`, `DIR-077`, `DIR-078` |
| AMB-021 | Where the input and output types of an adapter are | substitute an adapter with another meaning | In the document behind `terms`. A later version could carry them | P 3, step 5 and 5 | `DIR-063`, `DIR-079`, `DIR-080` |
| AMB-022 | Words for coverage, default budgets | report "nothing found" for a source that nobody asked | Five words for a source. The answer says whether it is incomplete and why. No default budgets | P 3, steps 2 and 6 | `DIR-010`, `DIR-014`, `DIR-075`, `DIR-076` |
| AMB-023 | Form of a quote | treat a search result as a booking | An offer is no quote. The members of a quote are named. Without one nothing is reserved | P 3, step 7 | cannot be shown by a search |
| AMB-024 | Order, meaning of the caps, last criterion | return other first choices under the same policy name | Exact order, caps replace the count, `EXPIRED` has an own list. It is one possible policy | P 4, Illustrative local selection | own tests of each program. No expected order in the suite, since it is no network rule |
| AMB-025 | What the basis of evidence consists of | carry history over a change that others treat as new | One portable reference: SHA-256 over offer without sequence and expiry, and the selected rail | P 4, Evidence scope | `BAS-001`, `BAS-002` |
| AMB-026 | Whether equal labels are enough to accept | accept `terms-v1` without knowing the text | Discovery compares labels. Acceptance needs the digest of an immutable document. Digest labels are recommended | P 2, Fields and 5 | `OFF-169`, `DIR-055` to `DIR-057`, `DIR-081` |
| AMB-027 | What `series` is, how disputes and reversals differ | count one refund in two ways | Defined. If a part of the unit is missing, the amount is held. A dispute about the payment does not touch the result | P 4 | `EVD-009`, `EVD-015` to `EVD-018` |
| AMB-028 | Two fees on one unit | give or withhold paid support | Without an explicit partition that adds up, withhold it. This is a rule for every reader. It was only a limit of the SDK before | P 4, Allocation example | `EVD-006`, `EVD-007` |
| AMB-029 | A missing and a differing fact together, types, extra fields | give two verdicts for one observation | A difference beats a missing fact. Extra fields and other types are refused | C, Comparison rule | `CAS-028` to `CAS-039` |
| AMB-030 | Words for "refused" and "not known" | drop a candidate that is only unknown | Eight classes of refusal. `INCOMPLETE` is unresolved and no refusal | P 3, Classes of refusal | all negative cases |
| AMB-031 | Form of a commitment | commit on selection | A commitment needs a quote that is bound to the exact records. The owners of the commitment stay as they are | P 3, step 7 | cannot be shown by a search |
| AMB-032 | Fields of a finding, delay until maturity | show `OBSERVED` or `TRIAL` for the same receipts | A finding without them, outside its window or from its own subject has no current utility. Maturity concerns the payment only. No default delay | P 4 | `EVD-019` to `EVD-024`, `EVD-033` |
| AMB-033 | The published fee floor | count or withhold support | LIQ-017 owns the floor. An observer that has none configured withholds the cohort. The suite uses no floor | R, SD-07 | none, the interface has no floor |
| AMB-034 | Whether issuer and host must agree | call the published example a forgery | They need not agree. The authentication profile fixes the endpoint policy | P 1 | `OFF-001` |
| AMB-035 | How five kinds of information stay apart | hide sponsorship in a rank | They must not become one number. Affiliation that was not stated is unknown | P 4 | `EVD-025` to `EVD-032` |
| AMB-036 | Who has a share | pay a publisher because of a name | No share follows from a name. Four records stay separate | P 4, R SD-05 | `EVD-005`, `EVD-006` |
| AMB-037 | Which messages the profile speaks | accept work over a search interface | Signed offers, signed withdrawals and one GET. Nothing else | P 1 | shown by the interface |
| AMB-038 | How continuity is shown | carry a reputation over a change of control | No record of continuity in this version, so nothing carries over | P 4, Evidence scope | `EVD-038`, `EVD-039` |
| AMB-039 | Whether the Python files are part of the rule | copy the SDK instead of the text | They are not. Nobody has to read them | C and P, first lines | the clean room itself |

## Points that the suite found

A third outside tool wrote the examination cases from the same text, again without a look at a program. Where the text allowed several outcomes it marked the case as open. That gave 26 points (OP-01 to OP-26) with 50 cases. All are settled. [OPEN-POINTS.md](../../OPEN-POINTS.md) lists each point with its decision and its place in the text, and [CHANGES.md](../../CHANGES.md) each case that changed.

The builders and the author of the suite did not see each other's lists. 16 of the 26 points ask a question that the builders had asked too (OP-01 to OP-09, OP-11, OP-13, OP-16, OP-18, OP-23 to OP-25). Most of the others are details of the examination interface. That separate readers stumbled over the same places is good evidence that these were real gaps.

## What the register does not show

- It holds the gaps that these readers noticed. A sentence that all of them read in the same wrong way does not appear here.
- It covers CORE-104. The other chapters of the specification have not been read in this way. The [matrix](../../QUALIFICATION-MATRIX.md) shows that they stay at a lower level.
