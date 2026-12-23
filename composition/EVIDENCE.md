# What evidence shows, for each consequence

**23 December 2026 · Review material for the integration candidate.** This page supports [proposed CORE-102](../docs/proposals/temporal-standing/README.md). It adds no requirement. The findings behind it are in the [review](REVIEW-2026-12-23.md).

A hotel receiver found that a room was closed, booked it anyway and signed the booking. The signature was valid. A guest who only checks signatures would have accepted a booking that nobody was allowed to make. This page says what else to ask, and when the answer can be good enough.

## Five questions that one signature does not answer

| Question | Can be answered by | Not answered by |
| --- | --- | --- |
| Who said it? | Signature and a key confirmed in advance | A name inside the message |
| Was the effect allowed when it happened? | The owner of the last step checks standing and commits in one inseparable step. An observer sees the condition and the effect in order | An earlier approval, or a signature on the result |
| Did it happen? | The owner's own record, and somebody who sees the effect without that owner | A confirmation from a queue, an HTTP status or silence |
| Was it the right one? | Comparison with the bound owner, unit, amount and terms | A count, or "done" |
| Is this enough to rely on? | The parties decide before they start, for each consequence | The protocol or the executing party alone |

## When WWAA can establish a correct consequence

An authorized consequence can be shown to have happened correctly, and only within its scope, when all of the following hold.

1. **It was bound beforehand.** The parties fixed who may cause what, to which unit, up to which amount, under which conditions and from which sources these are read (TS-01).
2. **One owner controls the last step.** That owner checks the conditions and commits the effect so that nothing can come between the two. Every other way to the same effect passes through that owner or is excluded (TS-03, TS-06, CLS-008).
3. **Somebody else can see the result.** This can be the party that relies on it, a second owner whose own record has to match, or an observer whom the relying party chose (TS-07, TS-08).
4. **That observer sees the condition as well as the effect, and in which order.** Otherwise only the effect is shown, and not that it was allowed.
5. **At least one of those who would have to lie together does not.** If the owner and every observer work together, no signature reveals it.

None of this needs trust in everybody. It names the few on whom the result depends and divides the trust among them. It needs no general disclosure either. An observer can answer one fixed question and keep the rest private ([RV-02 and RV-03](../docs/proposals/uncertainty/REVIEW.md)). And it needs no central authority, because the parties of each agreement choose their own owners, observers and reviewers (UNC-01).

If only the first two conditions hold, the correct statement is: this owner says so, and here is who that is. For a cheap room that is often enough. The parties may agree on it.

## What cannot be established

| Case | Why |
| --- | --- |
| A private act that leaves no trace outside its owner | There is nobody else to ask |
| That something never happened, for example that nobody copied a file | One store shows only what it holds |
| That two keys belong to independent people | A key does not name its holder. This has to be known from elsewhere |
| That an owner and its observer did not agree on a lie | Both statements are valid |
| The state of a thing or the quality of care, from records alone | Somebody has to look |
| What an owner did who never answers again | Silence has several explanations |

The protocol does not repair these cases. It has to keep them visible.

## When the evidence is not enough

| Step | Rule |
| --- | --- |
| Name the state | Standing is UNRESOLVED if permission is unclear. The result stays unknown if the effect is unclear. These are two different gaps, and neither becomes a third kind of success (TS-02, TS-04) |
| Keep the exposure | Money, rooms and rights that may already be used stay reserved under the original operation. A timeout, a vote or a local cancellation releases nothing (TS-04, TS-06, UNC-05) |
| Ask the one who knows | Look up the original operation at its owner before anything new is tried (TS-04) |
| Use what was agreed | The parties can sign in advance what happens to a payment if no answer comes by a stated time. That divides a loss. It is not evidence that nothing happened (UNC-07) |
| Let others continue | Separately funded help and unrelated work go on (UNC-03, UNC-05) |
| Contest it | Reviewers can judge the evidence in their scope. They cannot create a missing permission (RV-05) |

Before they start, participants choose how much they want to risk. They can take one signed word for a small amount, ask for a second owner or an observer for a larger one, limit the amount, demand a deposit or a guarantee, or decline. A participant that offers less evidence must say so (TS-07, UNC-02). Nobody is forced to accept it (UNC-01).

## Should this hold for the whole protocol?

Yes, as one shared duty, and without a new requirement for each area. TS-07 and TS-08 already apply to every implementation that signs a result or claims conformance. Most areas below have rules of their own that say the same for their subject. What differs is what counts as the effect and who can see it. A profile for an area should therefore name five things: the effect, the owner of the last step, the conditions and their source, who can see the result without that owner, and what stays reserved while it is unclear.

