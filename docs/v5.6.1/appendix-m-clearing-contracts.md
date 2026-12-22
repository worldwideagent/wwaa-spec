# Appendix M — Clearing contracts

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix L — Origin evidence contracts](appendix-l-origin-evidence-contracts.md) · [Contents](README.md) · [Appendix N — Outcome-trust contracts →](appendix-n-outcome-trust-contracts.md)

<a id="page-543"></a>

## Appendix M.1 / proposal and decision contracts

<sub>[PDF page 543](wwaa-master-specification-v5.6.1.pdf#page=563) · section key `clear_wire`</sub>

**Proposed v5.6.1 application** · [178a / Keep obligations distinct from postings](11-utilization-and-systemic-economics.md#page-178a)

Draft field groups use existing canonical envelopes and exact asset units; they are not a deployed API.

| Artifact | Required immutable binding |
| --- | --- |
| Eligible obligation | Source issuer/operation/allocation/slice, debtor/creditor and mandate, asset, terms, maturity, open version/amount, prior discharges and fee evidence. |
| Clear proposal | Pool/epoch/proposal ID, full input and ordered entry manifests, asset registry, objective/verifier profile, d/c/r, participant set, residual plan and deadlines. |
| Prepare vote | Participant authority, exact proposal, affected reservation IDs/versions and irrevocable-until-decision rule. A dissent or missing vote cannot be counted as approval. |
| Decision / local receipt | Registry identity/sequence, COMMIT or ABORT, proposal and vote-set digests, authorization evidence; local journal/effect ID and application status. |

**CLR-001, CLR-003, CLR-007-009 / ILLUSTRATIVE SIGNED PAYLOAD**

```
proposal = {
  "profile": "vouch-clear-reference-0.1",
  "pool_id": "example:coop", "epoch": "42",
  "proposal_id": "<stable-id>", "stage": "CYCLE_ONLY",
  "asset": {"asset_id":"fiat:USD", "exponent":6},
  "input_digest": "<complete-authorized-snapshot>",
  "entries_digest": "<ordered-obligation-d-c-r-manifest>",
  "objective_profile": "max-gross-unit-v1",
  "assurance": "OPTIMAL", "potential_digest": "<evidence>",
  "principal": {"asset_id":"fiat:USD", "exponent":6,
                "amount":"48000000"},
  "required_consent_digest": "<all-affected-authorities>",
  "decision_registry": "<agreed-authority>",
  "prepare_by": "<UTC-offer-deadline>"
}
# All placeholders require actual validated artifacts and signatures.
# Every entry carries exact integer-string d, c and r amounts.
```

Pin field encodings, ordering, domain tags, supported algorithms, key history, skew policy and size limits. A request ID with a different digest conflicts. A snapshot re-solve has a new proposal ID; it cannot inherit another proposal's votes. Signatures authenticate the statement and authority, not the underlying trade.

Expose submit/snapshot, propose/verify, prepare, decision/status and local-apply interfaces through existing authenticated WWAP transport. Separate role capabilities; an operation response reports decision, local application and rail outcome independently.

<a id="page-544"></a>

## Appendix M.2 / scoped reservation records

<sub>[PDF page 544](wwaa-master-specification-v5.6.1.pdf#page=564) · section key `clear_schema`</sub>

This relational sketch makes the exclusion boundary explicit; production migrations must add the companion records and controlled routines.

**POSTGRESQL SKETCH / AMOUNTS ARE INTEGER UNITS IN THE PINNED ASSET**

```
CREATE TABLE clear_batch (
 tenant uuid, pool text, id uuid, asset text,
 proposal_digest bytea NOT NULL, phase text NOT NULL,
 PRIMARY KEY (tenant,pool,id,asset)
);
CREATE TABLE clear_obligation (
 tenant uuid, pool text, id uuid, asset text,
 source_slice_ref text NOT NULL, version bigint NOT NULL,
 debtor_ref text NOT NULL, creditor_ref text NOT NULL,
 terms_digest bytea NOT NULL, original_units numeric(38,0) NOT NULL,
 open_units numeric(38,0) NOT NULL, matures_at timestamptz NOT NULL,
 PRIMARY KEY (tenant,pool,id,asset),
 UNIQUE (tenant,source_slice_ref),
 CHECK (debtor_ref <> creditor_ref),
 CHECK (original_units > 0 AND open_units >= 0
        AND open_units <= original_units)
);
CREATE TABLE clear_reservation (
 tenant uuid, pool text, batch_id uuid, obligation_id uuid, asset text,
 units numeric(38,0) NOT NULL CHECK (units > 0),
 claim_version bigint NOT NULL, fence bigint NOT NULL,
 phase text NOT NULL CHECK (phase IN
   ('PREPARED','IN_DOUBT','COMMITTED','ABORTED')),
 PRIMARY KEY (tenant,pool,batch_id,obligation_id,asset),
 FOREIGN KEY (tenant,pool,batch_id,asset)
   REFERENCES clear_batch(tenant,pool,id,asset),
 FOREIGN KEY (tenant,pool,obligation_id,asset)
   REFERENCES clear_obligation(tenant,pool,id,asset)
);
CREATE UNIQUE INDEX clear_one_unresolved_reservation
 ON clear_reservation(tenant,pool,obligation_id,asset)
 WHERE phase IN ('PREPARED','IN_DOUBT');
```

The initial profile reserves the complete open claim while choosing a possibly smaller c. The posting service checks current claim version and source-book exclusivity across pools and every other payment path. The partial index protects only this table; it cannot enforce that wider authority by itself.

Required companions: immutable batch_entry, participant_vote, decision, local_effect, fee_evidence and rail_operation/inbox records. Scope their foreign keys through tenant/pool/batch/asset; link actual postings to the existing account and journal registry. Enforce one decision and one local effect per proposal/stage/book, and preserve all historical decisions.

Resolve party, asset and account references through governed registries. Only controlled routines may transition state or consume amounts; ordinary roles cannot rewrite source slices, prepared votes or posted history. Numeric(38,0) does not ensure that a chosen solver's integer range is adequate.

<a id="page-545"></a>

## Appendix M.3 / independent checks and commit

<sub>[PDF page 545](wwaa-master-specification-v5.6.1.pdf#page=565) · section key `clear_algorithms`</sub>

Solver output has no financial effect until the declared checks and the accepted decision protocol succeed.

**REFERENCE PSEUDOCODE / NAMED HELPERS REQUIRE IMPLEMENTATION**

```
def verify_unit_cost_proposal(snapshot, proposal):
    require_exact_input_profile_asset_and_consent_bindings()
    require_all_entries_once_and_integer_bounds()
    c = proposal.edge_flows
    require(0 <= c[e] <= snapshot.d[e] for e in snapshot.edges)
    require(inflow(c,v) == outflow(c,v) for v in snapshot.nodes)
    require(proposal.residual[e] == snapshot.d[e]-c[e]
            for e in snapshot.edges)
    if proposal.assurance == "OPTIMAL":
        # Forward cap d-c, cost -1; reverse cap c, cost +1.
        for a in positive_capacity_residual_arcs(snapshot, c):
            require(a.cost + proposal.pi[a.u] - proposal.pi[a.v] >= 0)
    # Lexicographic canonicality needs additional exact verification.
    return assessment_bound_to_proposal_digest()

def apply_decision(decision, local_book):
    validate_registry_decision_and_required_authority(decision)
    with local_book.short_transaction():
        prior = claim_effect_key_or_digest_conflict(decision)
        if prior.completed: return prior.result
        lock_source_claims_and_reservations_in_stable_order()
        require_exact_proposal_versions_and_current_fences()
        if decision.kind == "COMMIT":
            consume_named_slices_once_and_append_balanced_postings()
        else:
            require_authoritative_abort_and_release_reservations()
        append_immutable_effect_and_outbox()
    return durable_local_application_result()
```

Before any vote, the prepare transaction reserves the current source claims and records its immutable proposal binding; signing/publication follows through the outbox. After preparation, a clock timeout schedules status recovery. Only the valid decision path permits commit or release.

Validate every residual arc, including reverse arcs; checking the remaining obligation DAG alone misses improving reroutes. Reject arithmetic overflow, duplicate IDs and omitted rows. Large graphs may use a separately audited verifier service under an explicit trust/data-access policy; a compact hash is not its substitute.

External funding/conversion/payout calls use separately persisted economic operation keys outside SQL transactions. UNKNOWN observations retain reservations and enter a deduplicating inbox. Reconciliation must precede any replacement operation that could charge or discharge the same slice.

<a id="page-546"></a>

## Appendix M.4 / exact vectors and failure gates

<sub>[PDF page 546](wwaa-master-specification-v5.6.1.pdf#page=566) · section key `clear_fixtures`</sub>

The mathematical fixtures are checked. Distributed commit, custody and rail behaviors remain implementation qualification work.

| Fixture / requirements | Expected result |
| --- | --- |
| Ring / CLR-005, 011 | d=(12,15,10,11) USD on B&gt;A,C&gt;B,D&gt;C,A&gt;D; c=(10,10,10,10); r=(2,5,0,1); b=(A:+1,B:+3,C:-5,D:+1). |
| Fee units / CLR-001, 013 | In micro-USD, fees=(244898,306122,204082,224490), gross=(12244898,15306122,10204082,11224490). Each fee is half-up rounding of 2% of its own gross. |
| Nonunique optimum / CLR-006 | Unit arcs A&gt;B,B&gt;C,C&gt;A,B&gt;D,D&gt;A give two 3-unit optima. Distinct priority ranks 1,2,5,3,4 still give equal sums of 8. A defined lexicographic order chooses one. |
| DAG is insufficient / CLR-006 | Unit arcs A&gt;B,B&gt;A,B&gt;C,C&gt;A: clearing A&gt;B&gt;A removes 2 and leaves a DAG; A&gt;B&gt;C&gt;A removes 3. Reject the first claim of optimality. |
| Wrong asset or owner / CLR-001-003 | Same ticker/different network, duplicated source slice, missing creator mandate, assigned claim or previously paid invoice is ineligible. |
| Concurrent effects / CLR-008-010 | Two pools, a direct payment and set-off race for one claim. At most one reservation/effect wins; no partial release while a competing outcome is unknown. |
| Lost prepare/decision / CLR-008-009 | Crash, partition, equivocation or expiry after PREPARED cannot unlock by TTL. Recover one durable decision; reject a conflicting proposal/vote. |
| Partial/unknown rail / CLR-011-015 | Missing funding, late success, reversal, FX timeout and duplicate payout preserve liabilities and stable provider keys; no second discharge or fee collection. |

The accompanying arithmetic review exhaustively enumerates small integer circulations and cross-checks exact residual-potential certificates on 120 seeded four-node graphs. It also checks the ring, fee rounding, equal-priority tie and suboptimal-DAG counterexample. All assertions pass; no large-graph timing or distributed recovery result is claimed.

CLR-018 acceptance artifacts: machine-readable input/expected output, immutable policy/schema/solver versions, signed-proposal fixtures, journal diffs, fault traces, restore/replay comparison and measured resource bounds. Independent implementations must agree on acceptance and canonical bytes; where the profile allows multiple optima, their flow vectors may legitimately differ.

[← Appendix L — Origin evidence contracts](appendix-l-origin-evidence-contracts.md) · [Contents](README.md) · [Appendix N — Outcome-trust contracts →](appendix-n-outcome-trust-contracts.md)
