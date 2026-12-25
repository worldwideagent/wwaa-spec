# Differences between the implementations

**State of 24 December 2026 · [First results](first-examination/README.md) · [Final results](CROSS-IMPLEMENTATION-RESULTS.json)**

The Python SDK and a Go program that was written from the text alone were compared for the first time in this examination. This table lists every confirmed difference between them, and every place where both were wrong. For each one the text was read first. No program was the reference. In 104 searches that both supported, they found exactly the same candidates from the beginning.

XD-001 to XD-014 come from the published cases. XD-015 to XD-027, XD-030, XD-031 and XD-039 come from [generated inputs](differential.json) that no author of a case or a program had seen. They were found after all cases passed in both programs, which shows what a list of cases alone can miss. XD-028 and XD-029 come from the first reader of the [final review](FINAL-REVIEW.md), XD-032 to XD-038 from the second, XD-040 from the third, XD-041 to XD-049 from two more readers before a merge and from questions that followed from their reports, XD-050 and XD-051 from generated inputs of the new kinds, and XD-052 to XD-056 from an eighth reader, from random sequences that were compared with a small model of the text, and from the questions that followed. XD-057 came after the merge, while ways back for an issuer that lost its sequence were being tested, and XD-058 while its correction was examined. None of the readers had seen the earlier work. The fourth version of the Go program marked every answer after a handover as incomplete, until the text said when that applies. It has no number, since the runner hands over the state of every case in every direction and shows it by itself.

Each number is the `regression` mark of at least one case in the [fixtures](../../fixtures/README.md). The case fails when the difference comes back.

| Number | Severity | Cause | Cases | Passes in both programs now |
| --- | --- | --- | --- | --- |
| XD-001 | P1 | Underspecified text, missing in Python | `DIR-001`, `DIR-010` | yes |
| XD-002 | P1 | Ambiguity, stricter reading in Python | `OFF-161`, `SIG-011`, `DIR-074` | yes |
| XD-003 | P1 | Python defect | `EVD-019` | yes |
| XD-004 | P1 | Underspecified text, in both programs | `DIR-070`, `DIR-071`, `DIR-088` | yes |
| XD-005 | P2 | Ambiguity | `CAS-034`, `CAS-036` | yes |
| XD-006 | P2 | Ambiguity | `OFF-021`, `OFF-154` | yes |
| XD-007 | P2 | Go defect after the text was made exact | `DIR-014`, `DIR-075`, `DIR-076` | yes |
| XD-008 | P2 | The rule existed only in the Python program | `OFF-130` | yes |
| XD-009 | P2 | Ambiguity, and a defect in both programs | `CAN-009`, `CAN-010`, `CAN-011`, `CAN-012`, `CAN-013`, `CAN-021`, `OFF-179` | yes |
| XD-010 | P2 | Ambiguity | `CAS-028`, `CAS-029`, `CAS-030`, `CAS-031`, `CAS-033` | yes |
| XD-011 | P2 | Ambiguity of the interface | `EVD-046` | yes |
| XD-012 | P2 | Local limit in one program, no limit in the text | `OFF-183`, `SIG-053` | yes |
| XD-013 | P1 | Harness and Go | `EVD-012`, `EVD-013`, `EVD-014`, `EVD-040`, `EVD-041`, `EVD-042`, `EVD-045` | yes |
| XD-014 | P3 | Ambiguity of the interface | `CAS-035` | yes |
| XD-015 | P2 | Too wide reading in both programs | `DIR-089`, `DIR-090`, `DIR-091`, `DIR-092`, `DIR-093`, `DIR-094`, `DIR-095`, `DIR-096`, `DIR-097` | yes |
| XD-016 | P2 | Underspecified text, missing in Go | `EVD-050`, `EVD-051`, `EVD-052`, `EVD-053`, `EVD-054`, `EVD-055`, `EVD-056`, `EVD-057`, `EVD-058`, `EVD-059`, `EVD-060`, `EVD-061`, `EVD-062` | yes |
| XD-017 | P2 | Underspecified text | `EVD-063`, `EVD-064`, `EVD-065`, `EVD-066`, `EVD-067`, `EVD-068`, `EVD-069`, `EVD-070` | yes |
| XD-018 | P2 | Underspecified text | `EVD-071`, `EVD-072`, `EVD-073`, `EVD-074` | yes |
| XD-019 | P3 | Underspecified text | `EVD-075`, `EVD-076`, `EVD-077` | yes |
| XD-020 | P3 | Python defect | `EVD-078`, `EVD-079`, `EVD-080` | yes |
| XD-021 | P3 | Defect in both programs | `OFF-184`, `OFF-185`, `OFF-186`, `OFF-187`, `OFF-188` | yes |
| XD-022 | P3 | Underspecified text | `EVD-081`, `EVD-082`, `EVD-083` | yes |
| XD-023 | P3 | Defect of the Python adapter of the examination | `EVD-084`, `EVD-085`, `EVD-086`, `EVD-087` | yes |
| XD-024 | P3 | Rule that only the Go program had | `DIR-098` | yes |
| XD-025 | P2 | Contradiction in the text | `EVD-088`, `EVD-089`, `EVD-090`, `EVD-091` | yes |
| XD-026 | P3 | Ambiguity of the interface | `DIR-099`, `DIR-100`, `DIR-101`, `DIR-102`, `DIR-103`, `DIR-107`, `DIR-108`, `DIR-109` | yes |
| XD-027 | P3 | Defect of the Python adapter of the examination | `EVD-092`, `EVD-093`, `EVD-094`, `EVD-095`, `EVD-096`, `EVD-097`, `EVD-098`, `EVD-099` | yes |
| XD-028 | P1 | Defect in both programs, found by a reviewer | `DIR-104`, `DIR-105` | yes |
| XD-029 | P2 | Python defect, found by a reviewer | `CAS-040` | yes |
| XD-030 | P2 | Python defect, in its adapter | `EVD-100`, `EVD-101` | yes |
| XD-031 | P2 | Underspecified text | `EVD-104`, `EVD-105`, `EVD-106` | yes |
| XD-032 | P1 | Go defect, found by a reviewer | `DIR-110`, `DIR-111`, `DIR-112` | yes |
| XD-033 | P2 | Defect in both programs, found by a reviewer | `DIR-113`, `DIR-114`, `DIR-115`, `DIR-116`, `DIR-117`, `DIR-118`, `DIR-119`, `DIR-120`, `DIR-121`, `DIR-122` | yes |
| XD-034 | P2 | Defect in both programs, found by a reviewer | `DIR-123`, `DIR-124`, `DIR-125`, `DIR-126`, `DIR-127` | yes |
| XD-035 | P2 | Ambiguity, found by a reviewer | `SIG-055`, `SIG-056`, `SIG-057`, `SIG-058`, `SIG-059`, `SIG-060` | yes |
| XD-036 | P2 | Ambiguity of the interface, found by a reviewer | `EVD-107`, `EVD-108`, `EVD-109`, `EVD-110`, `EVD-111`, `EVD-112`, `EVD-113`, `EVD-114`, `EVD-115`, `EVD-116`, `EVD-117` | yes |
| XD-037 | P1 | The rule existed only in the Python program, found by a reviewer | `EVD-118`, `EVD-119`, `EVD-120`, `EVD-121`, `EVD-122`, `EVD-123`, `EVD-124`, `EVD-125`, `EVD-126`, `EVD-127`, `EVD-128`, `EVD-129`, `EVD-130`, `EVD-131`, `EVD-132`, `EVD-133`, `EVD-134` | yes |
| XD-038 | P3 | Ambiguity of the interface, found by a reviewer | `EVD-135`, `EVD-136`, `EVD-137`, `EVD-138` | yes |
| XD-039 | P2 | Underspecified text | `DIR-128`, `DIR-129`, `DIR-130`, `DIR-131` | yes |
| XD-040 | P3 | Python defect, found by a reviewer | `SIG-061`, `SIG-062`, `SIG-063` | yes |
| XD-041 | P1 | Text that covered a difference, found by two reviewers | `OFF-189`, `OFF-190`, `OFF-191`, `OFF-192`, `OFF-193`, `SIG-064`, `SIG-065`, `SIG-066`, `SIG-067`, `SIG-068`, `DIR-132`, `DIR-133`, `DIR-134`, `DIR-135` | yes |
| XD-042 | P1 | Contradiction in the text, in both programs | `SIG-069`, `SIG-070`, `SIG-071`, `SIG-072`, `SIG-073`, `SIG-074`, `SIG-075`, `SIG-076`, `DIR-136`, `DIR-137`, `DIR-138`, `DIR-139`, `DIR-140`, `DIR-141` | yes |
| XD-043 | P1 | Python defect, found by a reviewer | `DIR-142`, `DIR-143`, `DIR-144`, `DIR-145`, `DIR-146` | yes |
| XD-044 | P2 | Underspecified text, in both programs | `DIR-147`, `DIR-148`, `DIR-149`, `DIR-150` | yes |
| XD-045 | P2 | Underspecified text | `OFF-194`, `OFF-195`, `OFF-196`, `OFF-197`, `OFF-198`, `OFF-199`, `OFF-200`, `OFF-201`, `OFF-202`, `OFF-203`, `OFF-204`, `OFF-205`, `OFF-206`, `OFF-207`, `OFF-208`, `OFF-209`, `OFF-210`, `OFF-211`, `OFF-212`, `OFF-213`, `OFF-214`, `OFF-215`, `OFF-216`, `OFF-217`, `OFF-218`, `OFF-219`, `OFF-220`, `OFF-221`, `OFF-222`, `OFF-223`, `OFF-224`, `OFF-225`, `OFF-226`, `OFF-227`, `OFF-228`, `OFF-229` | yes |
| XD-046 | P2 | Python adapter, and a gap in the interface | `EVD-139`, `EVD-140`, `EVD-141`, `EVD-142`, `EVD-143`, `EVD-144`, `EVD-145`, `EVD-146`, `EVD-147`, `EVD-148`, `EVD-149`, `EVD-150`, `EVD-151`, `EVD-152`, `EVD-153`, `EVD-154`, `EVD-155`, `EVD-156`, `EVD-157`, `EVD-158`, `EVD-159`, `EVD-160`, `EVD-161`, `EVD-162`, `EVD-163`, `EVD-164`, `EVD-165`, `EVD-166`, `EVD-167`, `EVD-168`, `EVD-169`, `EVD-170`, `EVD-171` | yes |
| XD-047 | P2 | Python defect | `EVD-172`, `EVD-173`, `EVD-174`, `EVD-175`, `EVD-176`, `EVD-177`, `EVD-178`, `CAS-041`, `CAS-042`, `CAS-043`, `CAS-044`, `CAS-045`, `CAS-046`, `CAS-047`, `CAS-048` | yes |
| XD-048 | P2 | Defect of the Python adapter, and underspecified text | `DIR-151`, `DIR-152`, `DIR-153`, `DIR-154`, `DIR-155`, `DIR-156`, `DIR-157`, `DIR-158`, `DIR-159`, `DIR-160`, `DIR-161`, `DIR-162`, `DIR-163`, `DIR-164`, `DIR-165`, `DIR-166`, `DIR-167`, `DIR-168`, `DIR-169`, `DIR-170`, `DIR-171`, `DIR-172`, `DIR-173`, `DIR-174`, `DIR-175`, `DIR-176`, `DIR-177`, `DIR-178`, `DIR-179`, `DIR-180`, `DIR-181`, `DIR-182`, `DIR-183`, `DIR-184`, `DIR-185`, `DIR-186`, `DIR-187`, `DIR-188`, `DIR-189`, `DIR-190` | yes |
| XD-049 | P3 | A limit that stood only in the programs | `CAN-025`, `CAN-026`, `CAN-027`, `CAN-028`, `CAN-029`, `CAN-030`, `CAN-031`, `CAN-032`, `CAN-033`, `CAN-034`, `CAN-035`, `CAN-036`, `CAN-037`, `OFF-230`, `SIG-077`, `SIG-078`, `SIG-079`, `DIR-191`, `DIR-192`, `DIR-193`, `EVD-179`, `CAS-049` | yes |
| XD-050 | P2 | Go defect, and a sentence that was not exact | `DIR-222`, `DIR-223` | yes |
| XD-051 | P3 | Order that the text did not name | `DIR-220`, `DIR-221`, `CAS-050`, `CAS-051` | yes |
| XD-052 | P2 | Defect in both programs | `DIR-224`, `DIR-225`, `DIR-226`, `DIR-227`, `DIR-228`, `DIR-229`, `DIR-230`, `DIR-231`, `DIR-232`, `DIR-233`, `DIR-234` | yes |
| XD-053 | P2 | Text with two readings | `DIR-235`, `DIR-236`, `DIR-237`, `DIR-238`, `DIR-239`, `DIR-240`, `DIR-241`, `DIR-242`, `DIR-243`, `DIR-244`, `DIR-245`, `DIR-246` | yes |
| XD-054 | P1 | Go defect, and a sentence that said too much | `DIR-247`, `DIR-248`, `DIR-249`, `DIR-250`, `DIR-251`, `DIR-252`, `DIR-253`, `DIR-254`, `DIR-255`, `DIR-256`, `DIR-257` | yes |
| XD-055 | P2 | Python defect, and text with two readings | `DIR-258`, `DIR-259`, `DIR-260`, `DIR-261`, `DIR-262`, `DIR-263`, `DIR-264`, `DIR-265`, `DIR-266`, `DIR-267`, `DIR-268`, `DIR-269`, `DIR-270` | yes |
| XD-056 | P3 | Form of a request that the interface did not fix | `DIR-271`, `DIR-272`, `DIR-273`, `DIR-274`, `DIR-275`, `DIR-276`, `DIR-277`, `DIR-278`, `DIR-279`, `DIR-280`, `DIR-281`, `DIR-282`, `DIR-283`, `DIR-284`, `DIR-285` | yes |
| XD-057 | P2 | Text that said the opposite, and both programs followed it | `DIR-292`, `DIR-293`, `DIR-294`, `DIR-295`, `DIR-296`, `DIR-297`, `DIR-298`, `DIR-299`, `DIR-300`, `DIR-301`, `DIR-302`, `DIR-303`, `DIR-304`, `DIR-305`, `DIR-306`, `DIR-307`, `DIR-308`, `DIR-309`, `DIR-310`, `DIR-311`, `DIR-312`, `DIR-313`, `DIR-314`, `DIR-315`, `DIR-316`, `DIR-317`, `DIR-318`, `DIR-319`, `DIR-320`, `DIR-321`, `DIR-322`, `DIR-323`, `DIR-324`, `DIR-325`, `DIR-326`, `DIR-327`, `DIR-328` | yes |
| XD-058 | P3 | Form of a request that the interface did not fix | `DIR-329`, `DIR-330` | yes |

## XD-001 / A search with a known gap

| | |
| --- | --- |
| Python at `bf867c8` | An empty list, the same as for a search with no gap |
| Go, first version | Says that the answer is incomplete |
| Why | SD-02 asked for a “scoped failure or uncertainty” and gave no form |
| Rule | The profile now demands a yes or no and the reason (section 3, step 6) |
| Corrected in | SDK: `Search.complete` with reasons |

## XD-002 / An intact signed record that arrives with other white space or member order

| | |
| --- | --- |
| Python at `bf867c8` | Refused as malformed |
| Go, first version | Accepted, and it computes the canonical form itself |
| Why | The text said “intact” and named no form |
| Rule | A reader computes the canonical form. The layout on the way does not matter |
| Corrected in | SDK: any JSON layout is accepted, `publish` still writes the canonical one |

## XD-003 / Useful work whose payment is not yet mature

| | |
| --- | --- |
| Python at `bf867c8` | The work did not count |
| Go, first version | The work counts, the payment waits |
| Why | The text kept both apart. The program did not |
| Rule | Said more clearly: maturity concerns the payment and never hides a result of the work |
| Corrected in | SDK: only the paid support waits |

## XD-004 / An authentic newer record in a later version of the profile

| | |
| --- | --- |
| Python at `bf867c8` | Ignored. The older offer stayed usable |
| Go, first version | The same |
| Why | Nothing was said about a version that a reader does not know |
| Rule | A higher authentic sequence always replaces the older one. What a reader cannot use offers nothing |
| Corrected in | Both programs |

## XD-005 / Observations in which one fact is wrong and another is missing

| | |
| --- | --- |
| Python at `bf867c8` | Answered `CONTRADICTION` |
| Go, first version | Answered `CONTRADICTION` |
| Why | The order was open. The authors of the cases and of the programs could have chosen differently |
| Rule | A contradiction comes first, since no later fact can repair it |
| Corrected in | Text and cases. Both programs were right already |

## XD-006 / A record without the member `profile`

| | |
| --- | --- |
| Python at `bf867c8` | `MALFORMED` |
| Go, first version | `UNSUPPORTED` |
| Why | Both classes fitted the words |
| Rule | Every member is required. A missing one is malformed. Only a named other version is unsupported |
| Corrected in | Go |

## XD-007 / A conflict about another capability or audience

| | |
| --- | --- |
| Python at `bf867c8` | Said nothing about gaps |
| Go, first version | Called every answer incomplete |
| Why | The text did not limit the uncertainty to the query |
| Rule | Only a gap that could hide a candidate for this query counts |
| Corrected in | Go, and the new function of the SDK follows the same rule |

## XD-008 / An endpoint with a query part

| | |
| --- | --- |
| Python at `bf867c8` | Refused |
| Go, first version | Accepted |
| Why | The profile sent the reader to the validator of the SDK for its limits |
| Rule | The form of an endpoint is now in the profile. The reference to the validator is gone |
| Corrected in | Go |

## XD-009 / Numbers with a sign, a fraction, an exponent or beyond 9007199254740991

| | |
| --- | --- |
| Python at `bf867c8` | Refused all but `-0` and `-1` in the bare canonical form, and `-0` in an offer |
| Go, first version | Accepted them in the bare canonical form |
| Why | RFC 8785 allows them and the profile did not say that it is narrower |
| Rule | One rule for every number of the profile: digits only, from 0 to 9007199254740991 |
| Corrected in | Both programs |

## XD-010 / An observation of another type, or a field that nobody asked for

| | |
| --- | --- |
| Python at `bf867c8` | Refused |
| Go, first version | Compared a wrong type and answered `CONTRADICTION`. Ignored an extra field and answered `MATCH` |
| Why | The nine cases had examples and no rule for other input |
| Rule | Refused as malformed. `true` is not 1, and `"800"` is not 800 |
| Corrected in | Go |

## XD-011 / One amount above 9007199254740991

| | |
| --- | --- |
| Python at `bf867c8` | Refused |
| Go, first version | The row counted, the payment was withheld |
| Why | Neither the profile nor the interface named a limit for one row |
| Rule | One row holds at most 9007199254740991. A sum may be larger and is written as decimal text |
| Corrected in | Go |

## XD-012 / A record of more than 131072 bytes

| | |
| --- | --- |
| Python at `bf867c8` | Refused on arrival, accepted by the check of an unsigned offer |
| Go, first version | Accepted |
| Why | The limit stood only in the SDK |
| Rule | The limit is a rule of the profile, measured in the canonical form |
| Corrected in | Both programs |

## XD-013 / A history in which a correction is missing, loops or splits

| | |
| --- | --- |
| Python at `bf867c8` | That unit counts as unknown |
| Go, first version | The whole question stayed unanswered |
| Why | The text said “hold that unit”. The adapter of the examiner had to sort the rows and gave up as a whole |
| Rule | One broken history affects one unit and nothing else |
| Corrected in | Go: the program accepts unsorted rows. The rule left the adapter |

## XD-014 / A case that does not exist

| | |
| --- | --- |
| Python at `bf867c8` | `MALFORMED` |
| Go, first version | `UNSUPPORTED` |
| Why | The interface did not name the class |
| Rule | An unknown case is unsupported |
| Corrected in | SDK |

## XD-015 / A conflict of a settlement operator that no offer needs

| | |
| --- | --- |
| Python at `313f3ca` | Right for most needs. Called the answer incomplete when only a sponsored or unwanted paid offer allowed the operator |
| Go, second version | Called every answer for a service or an adapter incomplete |
| Why | The text said “could hide a candidate” and gave no test for it |
| Rule | A settlement record counts only when a usable offer meets the need and one of its rails fits and allows the operator |
| Corrected in | Both programs |

## XD-016 / A funder who is a party of the sale, or payments that run in a circle

| | |
| --- | --- |
| Python at `313f3ca` | No paid support |
| Go, second version | Counted as independent paid support |
| Why | The text excluded “circular trades” and did not say which rows show one |
| Rule | Rule 6 of “Counting” says which payments count, and names the circles that no reader of the rows can see |
| Corrected in | Go |

## XD-017 / A correction that raises the amount, or changes the funder, the class of funding or the time

| | |
| --- | --- |
| Python at `313f3ca` | Held as unknown |
| Go, second version | Took the last row |
| Why | The text named the four things that stay the same and was silent about the rest |
| Rule | A correction can take support away and never adds any. Otherwise a late row could turn sponsored support into independent support |
| Corrected in | Go |

## XD-018 / Two subjects in one role of one unit, a revision name that another unit uses, and the money of a unit with a broken history

| | |
| --- | --- |
| Python at `313f3ca` | One history for each role. The rest of the unit keeps its result and loses its paid support |
| Go, second version | One history for each subject. A name was searched in every unit |
| Why | The text spoke of the unit and of the subject, not of the role between them |
| Rule | Rules 1, 3 and 4 of “Counting”. One unit has one deliverer in each role |
| Corrected in | Go |

## XD-019 / A broken history of which every row has expired

| | |
| --- | --- |
| Python at `313f3ca` | Counts as expired |
| Go, second version | Counts as unknown for ever |
| Why | Two rules applied and none came first |
| Rule | It counts as expired, since it makes no present claim. A dispute from the past does not mark new work |
| Corrected in | Go |

## XD-020 / A second fee that a valid correction reduced to zero

| | |
| --- | --- |
| Python at `313f3ca` | Withheld the paid support of the first fee |
| Go, second version | One fee remains and counts |
| Why | The program looked at every revision of the second fee, not at its state |
| Rule | The last row of an intact history decides whether there is a fee |
| Corrected in | SDK |

## XD-021 / A `profile` value that is empty, has a space, or is `WWAP-SERVICE/x`

| | |
| --- | --- |
| Python at `313f3ca` | `UNSUPPORTED` for each |
| Go, second version | `MALFORMED` for each |
| Why | The classes overlapped for a value that names nothing |
| Rule | A value that is no identifier is malformed. Every other foreign value is unsupported |
| Corrected in | Both programs |

## XD-022 / A row that was observed after the time of the assessment

| | |
| --- | --- |
| Python at `313f3ca` | Left out |
| Go, second version | Counted as unknown, and a later correction hid the present state |
| Why | The text gave the assessment a time and did not say what it means for the rows |
| Rule | An assessment uses the rows observed up to its time, so a past one can be repeated |
| Corrected in | Go |

## XD-023 / A row whose revision has no name

| | |
| --- | --- |
| Python at `313f3ca` | Accepted |
| Go, second version | `MALFORMED` |
| Why | The adapter numbers the text revisions for the SDK and did not look at the name |
| Rule | The interface asked for an identifier already |
| Corrected in | Adapter of the SDK |

## XD-024 / A clock that has gone back

| | |
| --- | --- |
| Python at `313f3ca` | Uses the time that it is given |
| Go, second version | Held back records that it had seen at a later time |
| Why | The text asked for the latest possible time and did not say who applies that |
| Rule | The reader decides the time and then uses it. A clock that has gone back is uncertain |
| Corrected in | Go |

## XD-025 / A correction that uses a revision name of another unit or role, and the parts of rule 6 that nobody had tried

| | |
| --- | --- |
| Python at `1f6f843` | Only the history that uses the unknown name is broken |
| Go, third version | Both histories were broken. In a circle, an expired row of a broken history did not count |
| Why | “Private accounting” held both histories “until the original owner reverses the first”. “Counting” said that a name belongs to its unit and role. No record for such a reversal exists |
| Rule | A name that the history does not hold is unknown there and touches nothing else. A reference that identifies a row anywhere breaks both histories, and nothing reverses that. Whoever took part in a unit stays a party of it |
| Corrected in | Text and Go |

## XD-026 / A query that lists nobody as acceptable, or names settlement operators while it looks for settlement offers

| | |
| --- | --- |
| Python at `1f6f843` | An empty list accepts nobody. The list applies to the offer itself |
| Go, third version | An empty list was no condition. A conflict of an operator that nobody wanted made the answer incomplete |
| Why | The interface named the two lists and not their meaning |
| Rule | An empty list accepts nobody. With the role `settlement` the list of operators applies to the issuer of the offer |
| Corrected in | Interface and Go |

## XD-027 / An amount that is a number, a truth value or text with a sign or a leading zero

| | |
| --- | --- |
| Python at `1f6f843` | Accepted |
| Go, third version | `MALFORMED` |
| Why | The adapter turned everything into a number |
| Rule | The interface asked for decimal text already. It now says what that excludes |
| Corrected in | Adapter of the SDK |

## XD-028 / An authentic newer record that is larger than the limit

| | |
| --- | --- |
| Python at `1f6f843` | Refused before it was looked at. The older offer stayed on offer and the answer said complete |
| Go, third version | The same |
| Why | The rule for the size and the rule for the order of arrival stood apart. Each program applied the size first |
| Rule | The size is a rule like the others: the record is refused, offers nothing and still replaces the older one |
| Corrected in | Both programs |

## XD-029 / A fact that is a text with only a space

| | |
| --- | --- |
| Python at `1f6f843` | `MALFORMED` |
| Go, third version | `CONTRADICTION` |
| Why | The program was stricter than the sentence |
| Rule | Only an empty text is malformed |
| Corrected in | SDK |

## XD-030 / A row from a later time and a current row carry the same revision name, and a correction names it

| | |
| --- | --- |
| Python at `5bf82d3` | Counted as unknown |
| Go, fourth version | Used the current row and its correction |
| Why | The adapter linked a correction to the first row with that name, before the later row was left out. The library itself links by digest |
| Rule | An assessment uses only the rows that were observed up to its time. The rule stood there already |
| Corrected in | SDK |

## XD-031 / A second row of a history carries the name of an earlier row, and a correction names it

| | |
| --- | --- |
| Python at `7cf9f14` | Took the earlier row and counted the history |
| Go, fourth version | Counted as unknown |
| Why | The text said that names belong to a unit and a role, and not that a name belongs to one row |
| Rule | A name belongs to one row. When two different rows carry it, a correction of that name leads nowhere |
| Corrected in | Text, SDK |

## XD-032 / A contested settlement offer, and a search that asks for an operation the service itself does not name

| | |
| --- | --- |
| Python at `20b364b` | Says that the answer is incomplete |
| Go, fourth version | Says that it is complete |
| Why | The Go program asked the service for the operation of the search. The text asks the settlement offer |
| Rule | The settlement offer has to support what the service and the search name. The sentence stood there already |
| Corrected in | Go |

## XD-033 / A search that no offer can meet, for example a settlement service for free, beside a contested offer

| | |
| --- | --- |
| Python at `20b364b` | Says that the answer is incomplete |
| Go, fourth version | Says that the answer is incomplete, for some of these searches |
| Why | The text said that an answer is incomplete when something could hide a candidate, and gave no example of a need without any candidate |
| Rule | The empty answer to such a need is complete. The profile lists these needs |
| Corrected in | Text, SDK, Go |

## XD-034 / A signature was dropped for one offer, and the program starts again

| | |
| --- | --- |
| Python at `20b364b` | Every later answer is incomplete, also about other offers and after a newer record |
| Go, fourth version | The answers about this offer are incomplete although a signature is still accepted |
| Why | The text said that the successor reports its answers as incomplete, and not which ones |
| Rule | The statement names the key. Only an answer that this key could change is incomplete, and only while none of its signatures is accepted |
| Corrected in | Text, SDK, Go |

## XD-035 / A record that several classes of refusal fit, for example one that is too large and has a wrong signature

| | |
| --- | --- |
| Python at `20b364b` | Unauthentic |
| Go, fourth version | Malformed |
| Why | The text had a table of classes and no order |
| Rule | The profile gives the order. Authentication comes before the version and the limits, as for an arriving record. Generated inputs then showed that the Python adapter gave the wrong class for a record of another version with a broken member |
| Corrected in | Text, SDK, Go |

## XD-036 / A correction names a digest that a row of another unit carries

| | |
| --- | --- |
| Python at `20b364b` | Breaks only the history of the correction |
| Go, fourth version | Breaks both histories |
| Why | The profile speaks of a reference that identifies one row anywhere. The interface did not say how such a name looks |
| Rule | A name with `sha256:` and 64 digits identifies a row anywhere. When two rows carry it, a correction of it leads nowhere |
| Corrected in | Interface, SDK, Go |

## XD-037 / The funder is an account of the start allocation of `KNC-GENESIS`

| | |
| --- | --- |
| Python at `20b364b` | No independent paid support |
| Go, fourth version | Counts as paid support |
| Why | The names stood only in the code of the SDK. No customer earned this money, so the rule is right and the text missed it |
| Rule | The profile names the thirteen accounts. They are no independent funder, and their own work has no independent paid support |
| Corrected in | Text, Go |

## XD-038 / A row with an empty member of its economic unit

| | |
| --- | --- |
| Python at `20b364b` | Refused as malformed |
| Go, fourth version | Counted as unknown |
| Why | The profile says that a missing member holds the amount. The interface did not say who holds it |
| Rule | The observer holds the amount and passes no row. An empty member is malformed |
| Corrected in | Interface, Go |

## XD-039 / Two contested settlement offers, and neither has a payment way that the service accepts

| | |
| --- | --- |
| Python at `b78fad7` | Says that the answer is incomplete |
| Go, fifth version | Says that it is complete |
| Why | The text named the conditions for the service and did not say whether the contested offers count with what they say |
| Rule | They do not, since nobody knows what their issuer offers now |
| Corrected in | Text, Go |

## XD-040 / A signature that is a space, or a placeholder of the SDK

| | |
| --- | --- |
| Python at `8b8decb` | Refused as malformed |
| Go, fifth version | Refused as unauthentic |
| Why | The SDK had a rule of its own for these two texts. Both programs refused the record |
| Rule | Any nonempty text is a signature. The SDK still refuses these two before it asks the authentication profile, and it calls them unauthentic now |
| Corrected in | Python |

## XD-041 / One record of more than 1048576 bytes, for example a withdrawal

| | |
| --- | --- |
| Python at `01b50f7` | Not read. The offer before it stayed usable, and the answer called itself complete |
| Go, fifth version | Read. It replaced the offer |
| Why | The text let a reader stop within a record and gave it no class. So one offer was withdrawn for one reader and usable for the other |
| Rule | One record has at most 1048576 bytes as received. A longer one is malformed for everybody and changes nothing |
| Corrected in | Text, both programs |

## XD-042 / An authentic newer record with a fraction or a sign in a number

| | |
| --- | --- |
| Python at `01b50f7` | Not read. The older offer stayed usable |
| Go, fifth version | The same |
| Why | One sentence refused such a number. Another said that every authentic record that breaks a rule replaces the older one |
| Rule | The number rule belongs to reading and holds in every version. A record that cannot be read changes nothing |
| Corrected in | Text. Both programs were right already |

## XD-043 / A withdrawal whose key is retired, a restart, and then the older offer again

| | |
| --- | --- |
| Python at `01b50f7` | The withdrawn offer was a candidate again. The answer said that it is incomplete |
| Go, fifth version | The offer stayed withdrawn |
| Why | The SDK kept the lost sequence as a warning and did not compare with it |
| Rule | A held record without an accepted signature keeps its place. A lower sequence is stale |
| Corrected in | Text, Python |

## XD-044 / A conflict after the keys of all its records were retired

| | |
| --- | --- |
| Python at `01b50f7` | The answer was complete before a restart and incomplete after it |
| Go, fifth version | The same |
| Why | Both asked first whether a signature is still accepted |
| Rule | A held conflict stays one until an authentic higher sequence arrives |
| Corrected in | Text, both programs |

## XD-045 / An endpoint with `%` and no two digits after it, with a sign like `{` in the host, or with a square bracket at a wrong place

| | |
| --- | --- |
| Python at `01b50f7` | Accepted `%ZZ` and `{`, refused the bracket |
| Go, fifth version | The other way round |
| Why | Each program followed the address reader of its language |
| Rule | The text names the characters of a host, the form of the port and what follows a `%` |
| Corrected in | Text, both programs |

## XD-046 / A row of evidence with an unknown word, a space in an identifier or an unknown member

| | |
| --- | --- |
| Python at `01b50f7` | Accepted |
| Go, fifth version | Refused as malformed. It also refused the outcome `censored`, which the profile knows |
| Why | The adapter checked less than the interface says. The interface had left out `censored` |
| Rule | A row has exactly the named members and values. A censored outcome counts as unknown |
| Corrected in | Interface, both programs |

## XD-047 / Facts with `-0`, a member that appears twice, or half of a surrogate pair

| | |
| --- | --- |
| Python at `01b50f7` | Accepted |
| Go, fifth version | Refused |
| Why | The rules for reading stood only at the signed record |
| Rule | Facts are read with the same rules |
| Corrected in | Text, interface, Python |

## XD-048 / A need with 33 entries, an entry twice or a word that is no role

| | |
| --- | --- |
| Python at `01b50f7` | The program ended without an answer |
| Go, fifth version | Refused as malformed. Both accepted a word that is no effect |
| Why | The library refused the need, and the adapter did not translate it. No list of cases had a malformed need |
| Rule | Values of a need follow the rules of an offer. The list of needs that no offer can meet is closed |
| Corrected in | Text, both programs |

## XD-049 / An empty array at the 65th level

| | |
| --- | --- |
| Python at `01b50f7` | Accepted |
| Go, fifth version | Refused |
| Why | Both programs had a limit of 64, and the text had none. They counted differently |
| Rule | At most 64 levels, and the outermost object is the first |
| Corrected in | Text, Python |

## XD-050 / Eight signatures over one offer, all their keys retired, a restart, then one key accepted again

| | |
| --- | --- |
| Python just before `4e54eec` | Found the offer |
| Go, sixth version before its last corrections | Kept one of the eight signatures through the restart, so it found the offer with one of the keys and not with the others |
| Why | The text said that a record is handed over with its accepted signatures. At that moment none was accepted |
| Rule | Every kept signature is handed over, also one that is no longer accepted |
| Corrected in | Text, Go |

## XD-051 / A need with a wrong value and with a requirement that nobody can check. An unknown case name with an object that cannot be read

| | |
| --- | --- |
| Python just before `4e54eec` | Said unsupported in both |
| Go, sixth version before its last corrections | Said malformed in both |
| Why | Both refusals are right alone. No sentence said which comes first |
| Rule | A malformed need is malformed whatever else it asks for. An unknown case name is unsupported whatever the object holds |
| Corrected in | Text, Python, Go |

## XD-052 / Nine signatures over one offer, of which a reader keeps eight. An accepted one takes the place of a retired one, then the other key is accepted again and the present one is not

| | |
| --- | --- |
| Python at `79d3b79` | Complete, without the offer. After a handover the result also depended on the order of the signatures |
| Go, sixth version | Complete, without the offer. A mark that arose while the sources were being read again was lost at the end of the reading |
| Why | Both noted a signature that they turned away and none that lost its place |
| Rule | Every signature that is not kept counts as dropped. Reading the sources again ends only what was missing before it |
| Corrected in | Text, Python, Go |

## XD-053 / A successor accepts no signature over a held record. An authentic one arrives, and later its key is retired

| | |
| --- | --- |
| Python at `79d3b79` | Incomplete |
| Go, sixth version | Complete |
| Why | The text did not say when this gap ends |
| Rule | It ends when an authentic record of the key arrives, since the successor has then accepted it itself. A restart or a handover opens it again |
| Corrected in | Text, Python |

## XD-054 / A successor knows a sequence without its record, and no source has the record

| | |
| --- | --- |
| Python at `358e4c8` | Incomplete |
| Go, sixth version before its last corrections | Complete after all sources had been read again |
| Why | The text said that reading the sources again ends every gap |
| Rule | Only an authentic record with this sequence or a higher one ends it. This is W-02 of the final review. The examination could not show it before, since it handed over records alone |
| Corrected in | Text, Go |

## XD-055 / A successor gets a record that nobody can read, or reads a source again in which one record is refused

| | |
| --- | --- |
| Python at `79d3b79` | Complete after all sources had been read again. One refused record made its whole source count as unread, so an old gap stayed for ever |
| Go, sixth version | Incomplete until a new handover. A refused record counted as read |
| Why | The text did not name the first gap and did not say what reading a source means |
| Rule | No arriving record ends the first gap, since nobody knows what it said. A refused record was read |
| Corrected in | Text, Python |

## XD-056 / A request that has not the form of the interface: a member is missing, `restart` is false, a source is empty, an entry of `trust` names no key

| | |
| --- | --- |
| Python at `79d3b79` | Refused these. Answered a request without an `id`, and refused `capabilities` when its input was no object |
| Go, sixth version | Answered all of these |
| Why | The interface showed the forms and did not say what follows from another one. No signed record was affected |
| Rule | Everything has exactly the form that the interface gives, or it is malformed. `capabilities` does not look at its input |
| Corrected in | Interface, Python, Go |

## XD-057 / A signing key withdraws an offer before the reader accepts this key. Then the operator accepts it

| | |
| --- | --- |
| Python at `301855b` | Showed the old offer and called the answer complete |
| Go, seventh version | The same |
| Why | The text called the answers complete when a key is accepted again and said nothing about a new one. A reader refuses what it cannot check and keeps no note of it |
| Rule | A signing key that is accepted later is a gap for all answers, until all sources were read again. Whoever changes the keys tells the reader (AMB-054) |
| Corrected in | Text, interface, Python, Go |

## XD-058 / An entry of `trust` whose public key has capital hexadecimal digits

| | |
| --- | --- |
| Python at `301855b` | Took the key |
| Go, seventh version | Refused the request as malformed |
| Why | The interface said “64 hex” and not which letters. No signed record was affected |
| Rule | 64 lowercase hexadecimal digits, or it is malformed |
| Corrected in | Interface, Python |

## Mistakes of the examination itself

| Mistake | Effect | Correction |
| --- | --- | --- |
| The Go adapter tried only the first listed key of an issuer | `SIG-012` failed although the program was right | The adapter asks for each key. The first run stays published |
| The Go adapter left out an empty list | `EVD-037` failed although the program was right | The adapter writes the empty list. The first run stays published |
| The runner did not read the error output of a program | A program with much output could have stopped | The output goes to the console |
| The runner handed over records alone and left out every case with changed keys, 44 handovers of 784 | No case could show XD-053 to XD-055, and two reports did not say how much was left out | The interface has the whole state now, and every case with an answer is handed over |
| The runner read the answer of a program byte by byte. An answer of 1 MiB took two seconds | On a busy computer three of 60,000 generated inputs ran into the time limit and looked like a program without an answer | It reads in blocks. The self-test asks for an answer of 8 MiB |
| Four of the newest cases expected a wrong answer at first | Both programs answered otherwise, and the text was on their side | The cases were corrected before they were published, and the sentence behind two of them is plainer |
| 50 of the first 373 cases had several correct answers | They could not show a fault | The text was made exact. All 926 cases have one answer now |

## What no difference means

Two programs can misunderstand a sentence in the same way. XD-004, XD-028, XD-033, XD-044, XD-052 and XD-057 show it: both were wrong together. No comparison finds that. A question about an unknown version brought up the first one, readers who worked out answers by hand the others. XD-032 to XD-038 were found after 60,000 generated inputs without a difference, since the generator never made such inputs. It does now. XD-041 was known before it had a number: a sentence in the text allowed both answers, and the list called that settled. Two readers showed that it was not. XD-041 to XD-049 again came after 60,000 generated inputs without a difference. The generator makes such inputs now, and it found XD-050 and XD-051 at once. XD-052 to XD-055 are about what a successor does not know. They too came after 60,000 generated inputs without a difference, since no input carried such a state. XD-057 is the plainest example: both programs did what a sentence of the text said, and the sentence was wrong. So agreement in these cases is evidence about these cases. The [register of ambiguities](SPECIFICATION-AMBIGUITY-REGISTER.md) lists every sentence that a reader had to guess at.
