# WWAP-SERVICE/0.1 / Service and settlement discovery

**Negotiated review profile · No dependency on a particular registry or SDK**

A directory can resolve a question such as “Who can independently examine a refused refund under these disclosure rules, and which accepted operator can settle their fee?” The requester needs a compatible combination. Discovering an examiner with no compatible way to pay it is a partial result.

## 1. Ownership and negotiation

Use existing [WWAP discovery](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-116), [origin advertisements](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-265), [manifest](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-514) and [settlement driver](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-140) contracts. WWAP owns the offer and accepted terms. WWAP-ROUTE finds candidates. The principal owns consent. Each receiver enforces its own effects. SPINE records authorized history. The utilization owner and SPINE-BOM identify actual dependencies. VOUCH alone records funded settlement. EigenVouch supplies observer-scoped evidence.

A publisher MAY add `service_catalog`, an array of signed origin records, to `GET /wwap/manifest` or provide those same records in a scoped feed. A legacy catalog without this section offers no evidence under this profile. When available, use the existing `/.well-known/wwap.json` alias or a bounded [Interest-Consult](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-524) to locate it. A directory MAY forward an intact record. It cannot sign for the origin without delegation. Do not scrape or enroll another service by default. Refuse missing required semantics. No WebSocket opcode, published identifier or accepted v5.6 contract changes.

## 2. Signed offer

For this profile use the canonical JSON rules of the negotiated envelope. A single advertisement has the body below plus exactly one `signature` string. Sign the ASCII profile followed by a zero byte and the canonical unsigned body. The agreed authentication profile binds the algorithm, verification authority, allowed signer roles, audience, key status and endpoint policy outside this record. Never take the verifying authority from its own advertisement. Preserve the original signed bytes and source. The example contains synthetic identifiers and omits the signature.

```json
{
  "profile": "WWAP-SERVICE/0.1",
  "issuer": "demo:service",
  "role": "service",
  "capability": "temporal-standing.examine",
  "release": "v1",
  "audience": "demo",
  "sequence": 1,
  "expires": 2000000000,
  "transport": "HTTPS",
  "endpoint": "https://service.example/api",
  "terms": "terms-v1",
  "proof": "proof-v1",
  "effect": "observe",
  "sponsored": false,
  "rails": [{
    "rail_id": "clearing",
    "asset_id": "KNC-GENESIS",
    "exponent": 6,
    "proof_policy": "book-v1",
    "finality": "booked",
    "operations": ["reserve", "status", "reconcile", "refund"],
    "allowed_issuers": ["demo:settlement"]
  }]
}
```

| Field | Required behavior |
| --- | --- |
| Issuer, audience, capability and role | Stable authority in an agreed namespace. Use `service`, `adapter` or `settlement` and a nonexclusive capability identifier. Names identify claims, never title to a market. A distributor explicitly authorized for one audience cannot reuse the offer in another. |
| Release, terms and proof | Resolve immutable versioned references before acceptance. Bind actual release digest, permitted use, licenses, duties, data boundary, delivery test, negative evidence, fees, limits, recovery, dispute, correction and exit. An opaque label needs a separately verified mapping. |
| Transport, endpoint and effect | `MCP`, `A2A` and `HTTPS` are adapter choices over an authorized HTTPS endpoint in this pilot. A service or adapter declares `observe` or `execute`. A settlement operator declares `settle`. Supporting a descriptor cannot establish tool or protocol compatibility. Protect disclosure and resources even on a read. |
| Sequence and expiry | Positive monotone sequence per (issuer, role, capability, audience). Expiry is exclusive integer Unix seconds. Enforce freshness, status authority, skew and rotation independently. Never reuse an old sequence after key replacement. |
| Sponsorship | Explicit Boolean. Every paid inclusion or ranking influence needs separate [NET-013–016](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-378) disclosure. An origin flag does not attest to relay neutrality. |
| Rails | Each alternative binds rail including network/domain, exact asset and exponent, proof policy, finality, operations and allowed issuers. An empty list on a service means no fee for this offering. It cannot authorize a later charge. |
| Operations | A service names required operations and nonempty accepted issuer set. A settlement operator advertises supported operations with an empty allowed-issuer list. Include status and reconciliation. Price, beneficiary, refund capability and deadlines are validated again at quote. |

The pilot rejects extra fields, duplicate keys, floats, ambiguous identifiers, credentials in URLs, non-HTTPS locators and unknown critical versions. Identifiers are 1–256 printable non-space ASCII characters. Counters use safe unsigned JSON integers. Exponent is 0–18, exactly 6 for KNC-GENESIS. Each offer carries at most 16 unique rail tuples and at most 32 distinct identifiers per operation or issuer list. Use [the SDK validator](https://github.com/worldwideagent/wwaa/blob/review/core-104-service-discovery/wwaa_core/services.py) for the trial subset. This restricts the pilot representation, without narrowing existing WWAA assets.

### Updates and withdrawal

The signed tombstone body contains only profile, issuer, role, capability, audience, a higher sequence and `withdrawn: true`. Keep the latest authenticated sequence and conflicts through restart. A stale mirror, expired successor, unsupported signed successor in this profile or withdrawal MUST NOT restore a predecessor. Quarantine divergent bodies at the same sequence. Repeated signatures on one body count once. Resolve by authenticated forward correction under the conflict policy. Never evict a controlling tombstone merely to free cache space. A new discovery path does not supersede status, charge or recovery obligations under a prior contract.

## 3. Automatic search and safe selection

1. Derive a need from the local contract. Bind the role, exact capability, scope, audience, effect, authority, terms, required evidence, operations, acceptable settlement domains and exposure. Validate before any private lookup. Keep a manual choice and an explicit no-match path.
2. Search permitted caches or approved origins within existing contact, byte, hop, fee and disclosure budgets. Verify issuer authority before considering an offer. A registry descriptor or translated record can suggest an origin. Never follow an untrusted URL or invoke an advertised endpoint as part of matching.
3. For each paid candidate join only matching tuples of rail, asset, exponent, proof policy and finality. Intersect the caller and seller issuer sets. Require the settler to cover the union of required operations. Check current status, actual payee support, coverage, limits, rail details and proof before binding a quote. A missing refund mechanism cannot be synthesized by a wrapper. For a free path check that the caller does not require a paid facility.
4. Match adapters separately. Bind their input/output types, principal, release, rights, source and downstream target in accepted terms. The service cannot donate its history to an adapter. An endpoint that accepts the same JSON is insufficient evidence of compatible meaning.
5. Return eligible alternatives, sponsorship labels, local reasons, query and policy references, coverage, age and truncation. A remote response MUST follow NET-013–016. A local shortlist need not be published. Distinguish an unsearched or stale source from no compatible candidates in the searched set. Quarantine disagreement. A private client can recalculate order on permitted inputs.
6. Before committing, revalidate the exact selected records and negotiate the quote under existing policy. Persist original intent and funding reservation. Do not issue a command while resolving a route. An outcome of `PAYMENT_UNKNOWN` requires original-owner recovery. A sponsored trial requires independent authority and cost bounds even if local ranking permits it.

## 4. Evidence that can improve future selection

Use at least two independent questions. Did the provider deliver the agreed utility? Was the same unit funded from a mature independent source? Keep the denominators, exposure, context, time window and provenance for each.

| History | Evidence of utility | Independent KNC support |
| --- | --- | --- |
| Correctly refused an ineligible request, with independent reason and business-state evidence | Yes for that examination predicate | Only the qualified examiner fee |
| Correct service during a free, sponsor-funded or fiat trial | May qualify | None for KNC. Keep any other qualified rail separate |
| Buyer paid but the result was wrong, missing or unobservable | Adverse or unresolved | None toward useful-service credibility |
| One result reported by a relay, an adapter and two mirrors | One result. Assess active contributors under their separate predicates | One economic unit, never four |
| Service remains valid, fee refunded in full | Preserve the supported result | Zero for the reversed amount |
| External payment outcome unknown | Evaluate actual work independently | None until finality and maturity |

**Private accounting.** Group by (series, source authority, original operation, delivered unit) before considering role. Carry the unit across revisions, splits and branches. Under [LIQ-012](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-178b) and LIQ-017, first reconcile the whole sale. Partition retained service fees into nonoverlapping qualified, sponsored, related, unresolved and other excluded amounts. Remove refunds, recapture and offsets once. Exclude principal, working capital, bonds, internal quotas, grants, circular trades and buyer-controlled funding from independent paid support. An ambiguous reversal holds the affected paid evidence. Re-evaluate control links and corrections before use. An unseen relationship is possible even after these checks.

**Allocation example.** An examination funded with 100 micro-KNC may pay 95 to the examiner and 5 to the adapter under an agreed license. Both can receive role-specific credit for verified work. That makes one sale and 100 total micro-KNC. If the single fee cannot be unambiguously partitioned for support, withhold that support. A separately contracted settlement service may earn its own fee on a separately admitted unit. The customer principal, logo, introduction and upstream idea cannot automatically claim a cut.

**Illustrative local selection.** The SDK first excludes observed adverse candidates and requires current independent utility on each selected role for its OBSERVED list. Unfamiliar or incomplete candidates require explicit TRIAL inclusion. Expired findings appear separately. Label and segregate sponsored offers. Within a category order by useful units capped at eight, then distinct qualified KNC funding groups capped at three, then the same comparison for the settlement role, then deterministic record references. The policy counts group diversity, never balances or raw fee magnitude. The caps are examples, not network constants. This local ordering makes no universal probability or EigenVouch propagation claim. If propagating, enforce [aggregation, caps, expiry and pre-normalization budgets](../../v5.6.2/wwaa-master-specification-v5.6.2.md#page-238). Prevent duplicate influence across roles and avoid using self-generated selection volume as independent merit.

**Evidence scope.** The example binds the canonical unsigned offer except sequence and expiry, plus the selected rail tuple. Changing the endpoint, role, proof, terms, audience, effect, rail or release resets this comparison even under the same release label. Retain the historical reference. Renewal alone cannot extend evidence validity. Require requalification across control change. Record distinct prior revisions and who supplied every premise. No public history, participant identifier or raw case data is required.

**Implementation limits.** The SDK models one paid fee per economic unit and one subject per role. It conservatively withholds ambiguous multi-fee credit. Rich allocations retain the full VOUCH rules. Its callbacks and caller-verified observations require external trust anchors and complete scoped history. It cannot establish control independence, actual usefulness, checkpoint durability, global search coverage or real settlement by itself.
