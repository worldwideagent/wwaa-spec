# Appendix BB — Integrated resilience

WWAA Master Specification v5.6.1 · Proposed text · 21 December 2026

> [Proposed reading copy](wwaa-master-specification-v5.6.1.pdf) · [Original authoritative edition](../v5.6/wwaa-master-specification-v5.6.pdf) · [Review status](RELEASE.md)
>
> © 2026 ryade76, publishing as The Higher Intelligence Agency. The text and figures are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code boxes and their captions are also dedicated to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). See the [repository licence](../../README.md#licence).

[← Appendix BA — Signing and device continuity](appendix-ba-signing-and-device-continuity.md) · [Contents](README.md) · [Appendix BC — Index and conservation contracts →](appendix-bc-index-and-conservation-contracts.md)

<a id="page-645"></a>

## Appendix BB / v5.4 cross-profile fixtures

<sub>[PDF page 645](wwaa-master-specification-v5.6.1.pdf#page=667) · section key `v54_cross_fixtures`</sub>

**Proposed v5.6.1 application** · [475a / What assurance survives composition?](37-mathematical-models-and-verification.md#page-475a) · [558a / Decide whether a claim can ship](appendix-p-implementation-audit.md#page-558a)

Exercise the changes where cryptographic state meets current authority and real obligations.

| Fixture | Required result |
| --- | --- |
| V54-T01 / cloned ephemeral tree | Fork one authorized RAM image and sign different payloads at the same leaf index. The optional stateful service must prevent duplicate allocation; local certificates and fresh-looking timestamps are insufficient. |
| V54-T02 / missing AND component | Remove the ML-DSA component from an accepted old envelope. Verification fails under the old policy; only a separate authorized new-suite admission can use pure SLH. |
| V54-T03 / recorded bootstrap | Reveal an old static decapsulation or initial channel secret after recording traffic. Classify exactly what remains recoverable; a deterministic rekey must not claim new secrecy. |
| V54-T04 / substituted client | Serve modified browser code that changes the recipient key or exports plaintext. The independent software-delivery/recipient-key gate must fail the stronger end-to-end assurance claim. |
| V54-T05 / unavailable pinned key | Remove key bytes behind a valid URI/hash or supply another parameter variant. No secret is encapsulated until the exact authenticated bytes and required status are available. |
| V54-T06 / migrated UNKNOWN payment | Change the crypto policy during an uncertain external capture. The replacement session retains the original operation and holds; it cannot create a second charge or release pledged funds. |
| V54-T07 / forged enrollment history | Present a new valid device signature derived from suspect enrollment evidence. Preserve the bootstrap limitation and review path; a new digest cannot repair the earlier false attestation. |
| V54-T08 / unsupported new KEM | Offer a new algorithm label with no qualified decoder, exact revision or interoperability vectors. Reject before accepting the confidential task; no fallback to an excluded scheme without renewed consent. |

Record suite/policy versions, input provenance, actual owner transitions, retained evidence, resource effects and unresolved results. These proposed scenarios extend all earlier signing, fork, care, warranty and mandate checks.

Document validation and example arithmetic are distinct from running these acceptance fixtures against a deployed implementation.

[← Appendix BA — Signing and device continuity](appendix-ba-signing-and-device-continuity.md) · [Contents](README.md) · [Appendix BC — Index and conservation contracts →](appendix-bc-index-and-conservation-contracts.md)
