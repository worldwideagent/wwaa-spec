# Historical inputs for the v5.6.1 composition review

The [original review](https://github.com/worldwideagent/wwaa-spec/tree/ce5f990f69a9220cef45cdad78dcc6f4f3c89c98/composition)
began on 21 December 2026 (US Central) on
`hardening/v5.6.1-compositional-correctness`. The [v5.6.2 master](../docs/v5.6.2/README.md)
now includes those proposed changes. The following table records the starting
points of the original review. For current input pins see [the verification record](evidence.json).
No production writes, signer
credentials, commercial calls or private deployment files are inputs.

| Repository | Starting revision on main | Prior state and build boundary |
|---|---|---|
| worldwideagent/wwaa-spec | af4baeabf8513842edb4bbfb9ea3acb21a863a7b | Clean. CONTRIBUTING fixes each publication. The public PDF is authoritative. Publisher authoring sources are absent. Conversion tools under tools/, no Python lock. |
| worldwideagent/wwaa | eb05b1bf97fe6c431b3b8aed33f111bb1fcc11f8 | Clean after fetching. The requested comparison revision is identical to HEAD. Previous checkout b1e6cb1 changed in 12 paths including CLI, commerce, receipt export and specification guidance. pyproject.toml specifies SDK 5.6.1 and ranges, no resolved lock. |
| worldwideagent/wwaa-poc | f4a3d3ff0ad74e0c3a2ed979d981650840c158a6 | Clean local main also contained seven unpublished review commits through 043b872cc9c2f96431a1b7080476138c89815b9d. Replayed with authorized sign-offs on the branch, identical tree at 510f200c4dcc5b734e33f57992f695a241525e72. Five base locks, image content lock, Python 3.12 checkout. CONTRIBUTING requires plane boundaries. |
| worldwideagent.ai | restricted operator repository | Clean independent worktree. Operator maintains build, package, Cargo and dependency evidence separately. HTTP discovery is observation only. No independent deployed revision attestation. |

## Pre-change probes

* The PDF, all conversions and conformance files passed 111 digest checks. The
  model reproduced 536 states, 3,296 transitions and six counterexamples.
  The receipt harness accepted 8 and rejected 45. The seven broker outcomes
  and three controls matched the pinned 6b04d58 source. The result JSON differs
  in the cryptography package version, 46.0.7 versus 50.0.0, on Python 3.12.16.
* SDK tests first reported 89 passed, three failures and eight errors without
  native liboqs. The same snapshot passed 100 with the pinned native 0.16.0
  library. This is an environment requirement.
* On an isolated checkout of 043b872, `make docs-check` rejected the reference
  to a generated run directory at CHECKOUT-5.6.md line 21. An existing working
  directory masks this failure. The unmodified offline tier was started separately.

## Baseline trace before repair

| Requirement or hazard | Owner and implementation | Existing evidence or missing case |
|---|---|---|
| CORE-09, CORE-95–100, CLS-018 | SDK commerce.OwnerJournal.process → ClosureBroker.receive → reserve → execute | tests/test_commerce.py exercises individual closure cases. Missing the combined first decisive receipt with competing successors. |
| CORE-02/03, ch. 2 pp. 102–104 | SDK spine.Spine.promote/read | tests/test_protocol_invariants.py tests separated roles. No dependency, durable adjudication, retraction or contiguous projection implementation. Treat as missing capability. |
| CORE-01/04, FLW and CLI | SDK spec_network, client worker and operator gateway | Check authority across local domains, implicit fallback and loss of a reply. |
| CLS-T01–16 and unknown execution | OpenStay commerce_close.LocalCommerce, agent operation journal and closure UI | tests/protocol/commerce_close and tests/protocol/node. One owner transaction masks independent delays. No competing interactive B/C clients. |
| Deployment and signing roles | P0–P4 negotiated independently | Package labels and served declarations cannot qualify combinations. No card, ACH, bank, independent physical or care operator is authorized for a live test. |

The accompanying inventory resolves the remaining families and source paths.
A textual occurrence is a research lead. A definition, tested runtime and
release authorization are three different kinds of evidence.
