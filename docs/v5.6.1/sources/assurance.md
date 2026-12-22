# 553a | Appendix P / Implementation audit | Trace one operation across owners
@ 37a 38a 39a 51a 93a 553 554 555 557 558 564 558a

## P.13 / CORE-101 application and audit method

Start with one supported operation. Walk its real transitions, including delayed messages, operator actions, background queues, external adapters, offline rights and restore paths. A machine inventory helps find dependencies. A reviewer MUST reconcile it with the code and the owners who can actually produce each effect.

## Draw the boundary

Assign a stable interaction ID. Record versions, capabilities, trust domains, operation and resource keys, authoritative state, external dependencies, every writer and the last point an effect can be stopped. Mark assumptions about time, ordering, finality, durability, availability, faults and operator powers. Identify shared limits even when different APIs name them differently.

## State what must survive

Name each local and end-to-end invariant once with its enforcing owner. For each dependency record the offered property, the relying transition, accepted evidence, scope, expiry or causal boundary, point-of-use test and remedy if the property fails. Trace races with an independent owner. Explain why simultaneous reliance cannot exceed a shared limit. Document which actions remain available.

## Exercise the dependency

Produce a permitted trace, a trace that should be refused, a competing order and a recovery from durable state. Include duplicate delivery, lost replies, changed bindings, stale credentials or writers, incomplete evidence, contradictory reports and interruption on both sides of commit when applicable. Record the expected and observed state for each authority. Use synthetic, non-sensitive inputs.

> The interaction register in composition/register.json is the implementation index. CMP-SPINE-001 and CMP-COMMERCE-001 identify the worked cases. JNY-01 through JNY-07 follow multi-profile journeys. The index cannot redefine a charter or owner invariant.

# 558a | Appendix P / Implementation audit | Decide whether a claim can ship
@ 39a 475a 553a 558 613 616 623 630 639 645 653 747a

## P.14 / CORE-101 proposed release gate

The claim owner MUST link each enabled interaction to an accountable reviewer and a reproducible evidence set. Record source revision, configuration, negotiated versions, input and expected result, actual result, command, environment, dependencies, exclusions and a digest or durable reference. Keep the reviewed evidence at the narrowest scope permitted by its privacy and retention policy.

## Required distinctions

A structural test checks representation. A signature test addresses an identified issuer and payload. An isolated transition test exercises one owner. A bounded exploration checks only its enumerated states and schedules. Integration evidence must identify independent stores and real failure boundaries. Operational evidence must identify the actual deployed actors and tested build.

For each applicable gate, distinguish missing, failed, blocked, passed within scope and inapplicable with a reason. Require a positive path, adverse controls that fail for the intended reason and recovered-state comparison. A fixture that bypasses an authority cannot support a claim about that authority.

## Review and change

A human reviewer independent of the implementation decision MUST inspect authority boundaries, excluded paths, overclaim risks, unresolved conflicts and non-automatable assumptions. Record the accountable role, reviewed scope, decision, date and evidence. An unresolved required row blocks the affected capability combination. Preserve unrelated verified operations.

A change to code, assumptions, authorities, versions, limits, retention, timing, delegation, storage or recovery MUST invalidate affected evidence until reviewed again. Trace transitive consumers. Re-run adverse and recovery cases before renewing the claim.

> Record release disposition in the evidence register and report. A successful build, green component check or pending review cannot substitute for that decision. Status on these pages describes a proposal.

# 668a | Glossary | Terms used across the new leaves
@ 37a 51a 102a 553a 654 668 735a 736a 738a 745a

## Supported composition

A combination of operations, capabilities, versions and dependencies that can run together under the declared profile. An enabled fallback, background worker or recovery tool can change which effects are possible.

## Relying transition and enforcing authority

The relying transition consumes a fact in deciding an action. The enforcing authority can make the fact true and keep it true for the agreed scope. A reporter or intermediary may be a different party.

## Point of use and fence

The point where a previously checked fact must still hold to admit an effect. A fence is a rule enforced at the consequential writer that excludes stale or incompatible work. An earlier read of the writer epoch alone cannot exclude a later race.

## Closure set and residual exposure

A closure set binds the relevant independent outcomes and the final covered delegation set. Residual exposure includes surviving money, service, capacity, liability, recovery or remedy obligations. A final charge may remain even when no service is due.

## Choice, slice and generation

A private coordination identity for an exclusive need, the smallest independently replaceable part allowed by its terms, and the ordered revision of the right to name a successor. A free successor still consumes that right.

## First decisive receipt

The arrival that makes a previously incomplete evidence set sufficient for the exact dependent decision, subject to revalidation at use. A receipt can be definitive for one owner while the combined decision remains pending.

## Recovery frontier

The authenticated boundary through which all required updates are known and reconciled. A high sequence number received across a gap is insufficient. An importer establishes current writer authority separately.
