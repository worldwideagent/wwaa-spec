# CORE-104 developer experience

**First examination: 23 December 2026 · SDK at [`bf867c8`](https://github.com/worldwideagent/wwaa/tree/bf867c81294f541ebd15d1507a0dda5fe8ea7c7c) · Synthetic data**

An outside coding agent that knew nothing about this project got the installed package, the published guide, the texts of the profile and a small [refund desk](../../developer/refunddesk/desk.py) with its own rules. The task is published as a [repeatable examination](../../developer/README.md). All commands of the first run are [preserved](developer-experience/first-run.json).

## Result of the first examination

| Question | Result |
| --- | --- |
| Time to the first working result | 2 minutes 1 second, without any manual change |
| Changes for the real application | 8: two offers rewritten, the unused settlement offer removed, the connection to the application, terms, a description, tests, one file moved |
| Changes for the nine starters | 45: nine mappings, nine descriptions, 27 made-up records |
| Source of the SDK read | Not once |
| Added dependencies | None |
| Tests | Own tests of the desk 3 of 3, connection 9 of 9, usual mistakes 6 of 6 |
| Starters | Nine checkers, nine integrations and 27 comparisons gave the published answers |
| Final word about each posting | Stayed with the desk. Its policy at the moment of posting decided, also after discovery |

So an outsider can connect an application without inside knowledge. The kit runs at once. It does not yet show how an area gets its observations, and three wrong integrations look valid.

## Integrations that look valid and are wrong

| Mistake | Noticed | What happened |
| --- | --- | --- |
| Extra field in an offer | yes | Refused with the file name |
| Wrong precision of an asset | yes | Refused, `wrong exponent` |
| Price without a settlement role | yes | Refused. The message names the first role that does not fit |
| Expected answers left in the challenge | yes | Refused with a general message |
| Other terms under the same release | **no** | The folder counts as ready. The new offer earned nothing from the old one: its history started at zero |
| `execute` promised by a program that only observes | **no** | The folder counts as ready |
| Kit used without its own mapping | **no** | The folder counts as ready although no observation of the area is ever read |

No check of a folder can compare an offer with a program. The honest answer is to say what was not checked.

## Findings

The outside developer rated DX-001 and DX-002 as P1. The review rates them as P2: nothing was authorized, no evidence passed to the changed offer, and the output already said that nothing was verified independently. The word `offline_ready` still invited a wrong conclusion.

| Finding | Severity | Observed | Correction | State |
| --- | --- | --- | --- | --- |
| DX-001 / Terms changed, release label kept, folder counts as ready | P2 | First run and second run. The history starts at zero, so nothing false is credited | The guide asks for digests as terms and release. The checker prints `terms_resolved: false`. No check of a folder can do more | Limit, stated |
| DX-002 / `execute` promised by a program that only observes | P2 | First run and second run | Generated services say `observe`. The checker prints `implementation_verified: false` | Limit, stated |
| DX-003 / A kit for an area never reads an observation of the area | P2 | All nine printed the same general report | Each kit now has a mapping, three native records and the comparison with its checklist | Corrected. The second run used all nine |
| DX-004 / Other JSON files next to the offers are refused | P2 | `terms.json` broke the check | The generated description and the guide say where terms belong | Corrected |
| DX-005 / A nested folder is not created | P3 | `No such file or directory` | The guide says that the parent folder has to exist | Documented |
| DX-006 / An extra answer field gives a general message | P3 | The message did not name the field | The message names the unexpected fields | Corrected |
| DX-007 / The test command of the guide needs the source | P2 | Second run: exit 4 from the installed package | The guide says so | Corrected |
| DX-008 / The generated signer has two arguments, `publish` wants one | P2 | Second run: `TypeError` | The guide shows both forms and the line that joins them | Corrected |
| DX-009 / The demo ignores unknown options | P3 | Second run: `--help` ran the demo | It prints its usage and refuses options. The guide says in which stage the second delivery is | Corrected |
| DX-010 / The guide shows no origin | P3 | Second run: the address of a manifest was refused | An example shows a bare origin and the address that the SDK asks for | Corrected |
| DX-011 / An expired offer is refused without that word | P3 | Second run: “unavailable or superseded” | The message is “offer expired” | Corrected |

## What the outside developer assumed or misread first

- `wwaa_client` has no command line. The commands are in `wwaa_core`.
- The function for one offer is called `services.validate`, the one for a comparison `verticals.evaluate`. Both names were guessed wrong first.
- The folder for a kit needs an existing parent folder.
- Every JSON file at the top of a kit is read as an offer.
- Pins and signatures in the kit are test doubles. They are no signing for production.
- A second connection to the same database is another path through the code. It is no other organization.

## Generated files

| File | Works at once | Says who does what | Bounded by default | Handles a missing answer | What was missing |
| --- | --- | --- | --- | --- | --- |
| `service.json` | yes | yes | mostly: a price that a free service does not need | not its task | Nothing says that release and terms are only labels |
| `adapter.json` | yes | yes | yes | not its task | The meaning of the translation stands only in the terms |
| `settlement.json` | yes, as a description | yes | yes | names the operations | It exists although nobody settles. No case for refund or finality |
| `integration.py` | yes | yes | yes, no address is contacted | yes, unknown and none differ | The mapping of the area. All nine printed the same general report |
| `README.md` | yes | yes | yes | yes | Two sentences about folders and JSON files |
| `examination/checklist.json` | yes | yes, one owner for each field | yes | yes | One decisive control for each area, no broad test |

None of the files prefers a vendor. All of them work from the installed package.

## What a real integration still needs from the developer

Signing keys and the check of the issuer. Readers for the native system. Storage for terms and releases. Authenticated transport with bounds. A driver for a settlement rail, when there is one. A checkpoint that survives a restored backup. An observer who does not depend on the operator. The guide lists these as duties of the application.

## Second examination, after the corrections

Another outside coding agent of another vendor got the same task with the corrected SDK at [`313f3ca`](https://github.com/worldwideagent/wwaa/commit/313f3ca). It did not know the first run. Its [commands and results](developer-experience/second-run.json) are preserved.

| Question | First run | Second run |
| --- | --- | --- |
| Time to the first working result | 2 min 1 s | 1 min 42 s |
| Time to the application with its own tests | 21 min 54 s for everything | 10 min 47 s to the green tests |
| Changes for the application | 8 | 8 files |
| Changes for the nine starters | 45 | 36: nine mappings and 27 records. No descriptions were needed |
| Source of the SDK read | Not once | Not once. One error message named a line |
| Tests of the desk and of the connection | 3 of 3, 9 of 9 | 3 of 3, 8 of 8 |
| Integrations that look valid and are wrong | 3 | 4 |

The kits improved: every starter now reads the records of its area. The four mistakes that stay invisible are the two known ones (other terms under one release, `execute` without a program), the expected answer used as the observation, and a generated kit run without any change. The last two print `MATCH`, together with `comparison_only` and `independently_verified: false`. A comparison cannot know where its input came from. That is why a match is no evidence of work anywhere in this specification.

The second run found DX-007 to DX-011. They were corrected afterwards and checked by hand. No third outside developer has seen these last corrections.

## Limits

- Two runs are examples, no statistics. Language models worked as the outside developers. A person may stumble over other things.
- The application is a synthetic one of 62 lines. Nobody connected a production system.
- The checker of a folder reads files. It never contacts an address, reads terms or runs the program.
