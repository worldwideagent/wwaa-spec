# Where the published requirements come from

This review locates **1,013 requirement candidates** and
**226 decisions** in the [public v5.6 edition](../docs/v5.6/README.md).
The [source inventory](inventory.json) also contains **7 labels from test cases**.
The [proposed CORE-101](../docs/v5.6.1/00-shared-contracts.md#core-composition)
and proposed DEC-227 through DEC-230 are outside these baseline totals.

| Relationship to the interaction register | Count |
|---|---:|
| Requirement candidate named explicitly by a register challenge | 89 |
| Requirement candidate with review routing only | 924 |
| Appendix O test labels captured as identifiers | 7 |
| Prior reconciliation decisions | 226 |

The earlier count of 931 identifiers without direct links includes the seven
test labels. A direct challenge can be adjacent, partial or unimplemented.
A suggested interaction is a place to investigate. Neither establishes that
a requirement passed a test. See the [coverage report](REPORT.md) for the
separate status of the actual interactions.

## Follow one record

Open [the trace index](requirements.json) and search for the exact identifier.
`source` points to the original chapter and folio. `line` is one-based in
that Markdown file. `section_key` identifies the published section.
`locator` distinguishes operative rows, paragraphs, headings, captions and
fixtures. Excerpts are shortened for navigation. Read the linked page for
the full conditions, exceptions and surrounding table or code.

The [charter](../docs/v5.6/00-shared-contracts.md#page-38) defines module
responsibilities. `contract_review_lead` proposes where to start using the
[Appendix P partition](../docs/v5.6/appendix-p-implementation-audit.md#page-554).
The actual enforcement authorities depend on the operation. In particular,
the charter owns the common rule while each service retains its own effects.

`direct_register_links` comes solely from [register.json](register.json).
`candidate_interactions` adds editorial routing for every CORE and DEC entry
and selected cross-family clauses. Follow these IDs into `interactions` for
the relying assumption, authority, commit boundary, adverse case, recovery
and proposed test references. Where only the family supplies a route, the
implementation mapping remains open. A fixture reference names a proposed
challenge even when no adapter exists.

## Source exceptions

- [Appendix O.3](../docs/v5.6/appendix-o-commerce-and-logistics-contracts.md#page-551)
  uses T-COM-01 to T-COM-04 and T-LOG-01 to T-LOG-03. The inventory matches
  the suffixes COM-01 to COM-04 and LOG-01 to LOG-03. They remain fixture-only.
  They cannot supply definitions for the three-digit requirement names.
- [LOG-005 and LOG-006](../docs/v5.6/26-logistics-and-custody.md#page-327)
  share a paragraph. Assigning which individual sentence belongs to which
  label needs an editorial decision.
- [SCA-005](../docs/v5.6/06-information-scarcity-and-supply.md#page-131)
  names the transition to HELD. Page 569 has a related constraint sketch.
  [CLR-010](../docs/v5.6/08-multilateral-obligation-clearing.md#page-148)
  names application of the clearing decision. Page 151 supplies an accounting
  equation. Both secondary locations remain visible beside the original
  inventory choice. CLR-006 has two verification examples on page 546.
- `other_occurrences` retains literal mentions and their page and line.
  A bare mention, a citation or a range endpoint is insufficient to identify
  a definition. The index does not infer individual mentions inside ranges.
  Decisions use the disposition cell because a row title can describe a
  rejected idea. A caption locates the accompanying block and can be
  illustrative.

## Family index

Links open the corresponding block of [machine records](requirements.json).
Direct counts refer to distinct identifiers explicitly named in challenges.
The two fixture groups are counted separately at the bottom.

| Family | Candidates | Direct | Review only |
|---|---:|---:|---:|
| [ATT](requirements.json#L36-L59) | 24 | 1 | 23 |
| [BDR](requirements.json#L60-L83) | 24 | 1 | 23 |
| [BND](requirements.json#L84-L107) | 24 | 1 | 23 |
| [CARE](requirements.json#L108-L133) | 26 | 1 | 25 |
| [CHN](requirements.json#L134-L153) | 20 | 1 | 19 |
| [CLI](requirements.json#L154-L177) | 24 | 1 | 23 |
| [CLR](requirements.json#L178-L195) | 18 | 1 | 17 |
| [CLS](requirements.json#L196-L225) | 30 | 1 | 29 |
| [CMS](requirements.json#L226-L245) | 20 | 1 | 19 |
| [COM](requirements.json#L246-L266) | 21 | 0 | 21 |
| [CORE](requirements.json#L271-L370) | 100 | 53 | 47 |
| [CRY](requirements.json#L371-L410) | 40 | 1 | 39 |
| [DSP](requirements.json#L637-L654) | 18 | 1 | 17 |
| [ECO](requirements.json#L655-L684) | 30 | 1 | 29 |
| [ELG](requirements.json#L685-L708) | 24 | 1 | 23 |
| [ENCL](requirements.json#L709-L732) | 24 | 1 | 23 |
| [EXP](requirements.json#L733-L758) | 26 | 1 | 25 |
| [FEV](requirements.json#L759-L782) | 24 | 1 | 23 |
| [FLW](requirements.json#L783-L810) | 28 | 1 | 27 |
| [FRK](requirements.json#L811-L838) | 28 | 1 | 27 |
| [HCE](requirements.json#L839-L862) | 24 | 1 | 23 |
| [HLD](requirements.json#L863-L890) | 28 | 1 | 27 |
| [IBC](requirements.json#L891-L918) | 28 | 1 | 27 |
| [IDX](requirements.json#L919-L942) | 24 | 1 | 23 |
| [LAB](requirements.json#L943-L966) | 24 | 1 | 23 |
| [LOG](requirements.json#L967-L974) | 8 | 1 | 7 |
| [MIG](requirements.json#L978-L989) | 12 | 1 | 11 |
| [MOD](requirements.json#L990-L1013) | 24 | 1 | 23 |
| [NET](requirements.json#L1014-L1037) | 24 | 1 | 23 |
| [PER](requirements.json#L1038-L1087) | 50 | 1 | 49 |
| [PRV](requirements.json#L1088-L1111) | 24 | 1 | 23 |
| [RCH](requirements.json#L1112-L1127) | 16 | 0 | 16 |
| [RES](requirements.json#L1128-L1145) | 18 | 1 | 17 |
| [RGT](requirements.json#L1146-L1165) | 20 | 1 | 19 |
| [RLK](requirements.json#L1166-L1189) | 24 | 1 | 23 |
| [SCA](requirements.json#L1190-L1207) | 18 | 1 | 17 |
| [SIG](requirements.json#L1208-L1231) | 24 | 1 | 23 |
| [SYS](requirements.json#L1232-L1257) | 26 | 1 | 25 |
| [TRU](requirements.json#L1258-L1281) | 24 | 1 | 23 |

Additional records include 226 entries in the [decision](requirements.json#L411-L636) register and the following fixture suffixes.

- [COM-01 through COM-04](requirements.json#L267-L270)
- [LOG-01 through LOG-03](requirements.json#L975-L977)

## Selected cross-references

Use the register column for explicit challenges. The review column gives
additional leads under the common CMP prefix and 001 suffix.

| Clause | Source | Register | Review |
|---|---|---|---|
| [CORE-02](requirements.json#L272) | [master_invariants](../docs/v5.6/00-shared-contracts.md#page-41) | SPINE | SPINE |
| [CORE-09](requirements.json#L279) | [master_economic_invariants](../docs/v5.6/00-shared-contracts.md#page-42) | COMMERCE, COMPUTE, OPENSTAY, RACE, RECONCILE | COMMERCE, RECONCILE, RACE |
| [CORE-47](requirements.json#L317) | [master_streets_invariants](../docs/v5.6/00-shared-contracts.md#page-65) | RIGHTS | CLIENT, RIGHTS |
| [CORE-90](requirements.json#L360) | [master_v55_funding_invariants](../docs/v5.6/00-shared-contracts.md#page-89) | None | HOLD, CLIENT |
| [CORE-95](requirements.json#L365) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | COMMERCE, CLIENT |
| [CORE-96](requirements.json#L366) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | RECONCILE, COMMERCE |
| [CORE-97](requirements.json#L367) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | COMMERCE, RACE |
| [CORE-98](requirements.json#L368) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | COMMERCE, CUSTODY, RACE |
| [CORE-99](requirements.json#L369) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | HOLD, COMMERCE, RACE |
| [CORE-100](requirements.json#L370) | [close_core](../docs/v5.6/40-commerce-closure-and-replacement.md#page-728) | COMMERCE | RACE, CLIENT, COMMERCE |
| [CLS-013](requirements.json#L208) | [close_payment](../docs/v5.6/40-commerce-closure-and-replacement.md#page-735) | None | RACE, HOLD |
| [CLS-018](requirements.json#L213) | [close_successor](../docs/v5.6/40-commerce-closure-and-replacement.md#page-736) | COMMERCE, OPENSTAY, RACE | RACE, HOLD, COMMERCE |
| [CLS-021](requirements.json#L216) | [close_custody](../docs/v5.6/40-commerce-closure-and-replacement.md#page-737) | None | RACE, ARCHIVE |
| [DEC-215](requirements.json#L625) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | COMMERCE, CLIENT |
| [DEC-216](requirements.json#L626) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | COMMERCE, RACE |
| [DEC-217](requirements.json#L627) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | RECONCILE, COMMERCE |
| [DEC-218](requirements.json#L628) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | COMMERCE, HOLD |
| [DEC-219](requirements.json#L629) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | RACE, COMMERCE |
| [DEC-220](requirements.json#L630) | [close_decisions_a](../docs/v5.6/40-commerce-closure-and-replacement.md#page-729) | None | RACE, CLIENT |
| [DEC-221](requirements.json#L631) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | COMMERCE, CUSTODY |
| [DEC-222](requirements.json#L632) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | RACE, HOLD, COMMERCE |
| [DEC-223](requirements.json#L633) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | RACE, CLIENT, COMMERCE |
| [DEC-224](requirements.json#L634) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | HOLD, COMMERCE |
| [DEC-225](requirements.json#L635) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | CLIENT, EXIT |
| [DEC-226](requirements.json#L636) | [close_decisions_b](../docs/v5.6/40-commerce-closure-and-replacement.md#page-730) | None | COMMERCE, ARCHIVE |

## Reproduce

From the repository root, use Python 3.9 or later. No dependencies or network
access are required.

```sh
python3 -B composition/trace_requirements.py
python3 -B composition/trace_requirements.py --check
```

The checker validates the source manifest and chapter hashes, page and
identifier inventory, declaration choices, reviewer and interaction links,
record counts and both generated artifacts. It rejects stale files without
rewriting them. Human review is still required for meaning, assumptions,
actual ownership and implementation coverage.

Original manuscript © 2026 ryade76, publishing as The Higher Intelligence
Agency. [CC BY 4.0](../LICENSE) covers the cited text. Formatting and excerpts
have been shortened for this locator. See the [repository terms](../README.md#licence).
