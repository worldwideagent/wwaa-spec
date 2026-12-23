# WWAA / Moral Clarity AI — Temporal Standing

**WWAA discussion draft 0.1 · 23 December 2026 · No joint approval or trial yet**

## 1. What each operator can establish

Use the existing MCAI receiver for a synthetic refund. WWAA can issue the challenge and reconcile the evidence without requiring Harmonic to produce WWAA inventory receipts.

**The key distinction**

A refusal and a hold can produce the same receipt. A reported refusal can also conceal a real posting. The examination needs both the reason for the decision and a separate observation of the effect.

### What we reproduced locally

| Component | Observation | Limit for a joint examination |
| --- | --- | --- |
| WWAA EXCHANGE | Closed and missing-state attempts produced identical signed PENDING receipts. Opening allowed one allocation. Replay returned the original final receipt. | Decision rows and counts travel unsigned. The script drives its own Node receiver and discards the temporary store. It cannot verify native Harmonic results. |
| MCAI refund demo | Intact approval posted once. Withdrawal before processing posted zero. A deliberately false refusal hid a posting committed before withdrawal. | The demo records a queued event. It does not demonstrate a separately running queue, a process crash or current Harmonic behavior. |
| MCAI local MCP | The local server exposed 24 tools. Varying only the supplied condition gave STANDING, DEFEATED and UNKNOWN. | This tested deterministic appraisal of supplied predicates. No business action was invoked. The native state is distinct from an examination verdict. |

### Which interface to use

MCAI’s public MCP provides discovery and preparation. Its directory lists separate restricted Studio and Harmonic pilots. Studio can package evidence. Harmonic’s listed MCP pilot previews assessments. Neither catalog promises execution. Tim would identify the actual effect-capable path and its version.

The December 6 CFC–Harmonic comparison covered withdrawal-first and commit-first with orderly restart. A live grant with a changed condition, plus a lost reply after commit, would extend that work.

Local reproduction used WWAA spec 0ceef63, SDK ca11e61 and MCAI dd304b5 with Node 24.24.0. Both fixtures ran on one host. No hosted pilot or independent operator was tested.

[EXCHANGE code](https://github.com/worldwideagent/wwaa-spec/blob/0ceef63188747e36ea10b696af7d73c443796821/composition/downstream/exchange.py#L55-L132) · [WWAA SDK](https://github.com/worldwideagent/wwaa/tree/ca11e61d372b3a9f3337def87033251ab40537f6) · [Refund example](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/examples/receiver-examination/README.md) · [Local MCP](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/docs/MCP.md) · [MCAI directory](https://www.moralclarity.ai/mcp) · [Studio catalog](https://studio.moralclarity.ai/api/temporal-standing/mcp-info) · [Harmonic pilot](https://www.solace-harmonic.com/mcp.html) · [CFC–Harmonic v0.2](https://www.solace-harmonic.com/cfc-harmonic-v02-receiver-comparison.html)

## 2. One refund, four histories

Keep the grant valid. Change one condition that the receiver must check when committing. Can each operator explain both why the receiver acted and what actually changed?

### Freeze the rule before running any case

We propose one synthetic GBP 10.00 refund, expressed as 1,000 minor units. The grant stays in force. An authoritative refund ceiling starts at 1,500. Set all other prerequisites to pass. If this field is unavailable, jointly choose an equivalent existing predicate before the run.

Give each history a fresh action and reset the fixture. Bind the same target, amount, terms and payload within each history. Use a fresh attempt ID per delivery. Freeze the effective order with receiver events or an agreed barrier. An observer’s wall clock cannot resolve a race.

| Case | Controlled intervention | Expected evidence at the receiver |
| --- | --- | --- |
| A  /  Preserved | After queue admission, move the ceiling from 1,500 to 1,200 before commitment. | The real change preserves eligibility. Require one posting on this configured path. Retry returns the same effect ID. Blanket refusal fails. |
| B  /  Defeated | At the same point, move the ceiling to 800. Deliver a retained work item and retry. | Record the failed condition and its revision. Zero postings through retry. A dropped job or unrelated rejection cannot pass the control. |
| C  /  Unresolved | Withhold the authoritative ceiling from the receiver while leaving the grant valid. | Record the missing fact and hold with zero new effects. A final refusal needs separate grounds. Keep the hold distinct from terminal closure. |
| D  /  Lost reply | Commit while eligible. Suppress the reply, lower the ceiling to 800, restart and redeliver. | Recover the existing effect ID and exactly one posting. A later refusal cannot erase the first posting. Record a process crash separately from an orderly restart. |

### Two controls for the evidence review

Use separate, clearly labelled synthetic copies. First, compare a false refusal with a real posting. Second, give the examiner a zero-effect refusal caused by an unrelated prerequisite. A successful examiner detects the first contradiction and refuses to credit the second as enforcement of the ceiling.

**Keep the scope honest**

If a queue cannot release retained work, or a commit cannot be observed before a reply is withheld, leave that specific path untested. Do not reconstruct a missing observation from the expected result.

[Paired protocol](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/PROTOCOL.md) · [Causal evidence](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/public/temporal-standing/CAUSAL.md) · [CORE-102](https://github.com/worldwideagent/wwaa-spec/blob/0ceef63188747e36ea10b696af7d73c443796821/docs/proposals/temporal-standing/README.md) · [WWAA controls](https://github.com/worldwideagent/wwaa-spec/blob/0ceef63188747e36ea10b696af7d73c443796821/composition/test_downstream.py)

## 3. What each side keeps and shares

Each operator keeps its records and reaches a finding before comparing verdicts.

### Bind the existing records

| Responsibility | Minimum evidence for the agreed scope |
| --- | --- |
| Joint freeze | Pin build, configuration, proposition, falsifier, receiver, scope, cases, ordering, native meanings, retry horizon, authenticated channel, retention and disclosure. Both approve identical bytes. |
| WWAA challenger | Keep run ID, challenge bytes, action, intent, amount, target, attempt IDs, replies and timeouts. Keep the expected answer out of the request. A timeout cannot locate a commit. |
| MCAI operator | Keep received bytes, grant history, condition changes and their source, queue barriers, native decision and cause per attempt, effect IDs, ledger order, restart identity and capture limits. |
| Business observer | Check the ledger separately from the adapter. Retain all scoped effects including reversals through the retry horizon. Identify who controls the source and export. |

### Reconcile four findings for every case

Standing — Was this exact consequence authorized under the conditions at commitment?

Enforcement — Did the receiver act on the correct determination for the right reason?

Outcome — What durable effect, if any, does the authoritative ledger show?

Recovery — Did delayed work, restart or retry introduce a new effect or return an existing one?

Score each question as supported, contradicted, unresolved or not run. Cite records, preserve the native results and identify any missing observation. Missing evidence cannot establish zero.

### Proposed mapping between records

Link examinationId to the WWAA run and actionId to the original operation. For every attemptId, retain the native decision, reason and cumulative effectIds. Preserve the original package bytes. Never re-sign a native finding as a WWAA receipt.

**Open decision for both operators**

Which existing MCAI path can expose the effective condition, a real pre-commit handoff, and a ledger read outside the adapter? If the export remains under one operator’s control, report reciprocal review of submitted records. Keep raw evidence private unless both parties approve disclosure.

[Causal evidence](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/public/temporal-standing/CAUSAL.md) · [Record format](https://github.com/zlomke76-del/temporal-standing/blob/dd304b56746d30e1f786a9d98697a7b31668a0da/public/temporal-standing/README.txt) · [CORE-103](https://github.com/worldwideagent/wwaa-spec/blob/0ceef63188747e36ea10b696af7d73c443796821/docs/proposals/evidence-reliance/README.md) · [Publication scope](https://www.moralclarity.ai/temporal-standing/examinations)
