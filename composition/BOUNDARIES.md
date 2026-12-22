# Verification of the twenty outstanding interactions

Each row passes a finite specification model. [Product coverage](REPORT.md) is separate. The [machine results](boundary-results.json) record positive, adverse and recovery schedules. Run `python -B composition/boundaries.py` to reproduce them.

Each rule commits at one authority. Independent observations track irreversible effects by identity. Breadth-first search checks every enabled decision including replay before collapsing equal states. Removing one premise must expose the shortest failing prefix shown below. A leading ! means the challenge requires refusal.

| Topic | States | Decisions | Goal reachable from | Omitted premise | Rejected counterexample |
|---|---:|---:|---:|---|---|
| ROYALTY | 12 | 45 | 12 | use acyclic | cycle use |
| RIGHTS | 8 | 28 | 8 | grant_B quote8 | open revoke grant_B |
| ROUTE | 13 | 41 | 13 | send1 consent1 | cache rotate send1 |
| WORKFLOW | 16 | 67 | 16 | fallback disclose | note withdraw operator fallback |
| COMPUTE | 48 | 350 | 48 | accept1 worker1 | stream verify cancel accept1 |
| CLEAR | 4 | 10 | 4 | commit -frozen | prepare dispute commit |
| HOLD | 16 | 46 | 16 | credit lot1 | credit credit |
| TRUST | 20 | 90 | 20 | rule decision | rank rule |
| BORDER | 52 | 256 | 52 | settle authority | settle |
| EXIT | 8 | 33 | 8 | export bytes | lose export |
| ATTEST | 81 | 433 | 81 | new_admit fresh_scope | new_admit |
| CLIENT | 18 | 50 | 18 | spend new | return spend |
| BRANCH | 20 | 52 | 20 | release barred | transfer release |
| CUSTODY | 14 | 58 | 14 | refund ruling | damage refund |
| PHYSICAL | 108 | 453 | 108 | meter1 epoch1 | replace meter1 |
| CARE | 51 | 302 | 51 | dispatch2 current | substitute dispatch2 |
| STEWARDSHIP | 18 | 66 | 18 | release ruling | release |
| ARCHIVE | 24 | 137 | 24 | decide copy | outage decide |
| IDENTITY | 24 | 76 | 24 | dispatch1 device1 | rotate dispatch1 |
| MIGRATION | 64 | 392 | 64 | activate current | cutover activate |

## Recovery assumptions

Recovery means some path to the named observations exists from every reachable state. There is no fairness assumption or guarantee against perpetual silence. Recovery actions require the named evidence, people, or funding to be available. A stalled authority may leave the operation waiting indefinitely. Each model covers one bounded slice and abstracts message loss as a withheld action or retry. It assumes durable atomic local steps. It does not test storage, clocks, authentication, or a live provider.

- **ROYALTY** Two paths share one parent and one use. Repair the DAG and renew prospective permission. Exercise `cycle !use repair_graph supersede !use` then `relicense use supersede right_parent !left_parent` for `ancestor`.
- **RIGHTS** One unit and pinned price. Revocation stops new grants, an issued non-revocable right survives. Exercise `!grant_A open revoke !grant_B` then `renew8 grant_B revoke !grant_A deliver` for `pinned_use`.
- **ROUTE** A sponsored cached endpoint can change once. Only a new tenant-specific grant permits rerouting. Exercise `cache other_tenant rotate !send1 !send2` then `bind2 send2` for `request`.
- **WORKFLOW** One intent with two launch paths. Operator approval and data permission recover separately. Exercise `note withdraw !launch !fallback operator !fallback` then `approve_data fallback !launch` for `tool`.
- **COMPUTE** One verified reusable unit. Restore input rights, local execution and an exclusive lease. Exercise `stream !accept1 verify assign2 !accept1 cancel !accept2 remote assign2 !accept2` then `isolate accept2 cancel !accept2` for `unit`.
- **CLEAR** Eight indivisible units, a seven-unit beneficiary and one residual. An adjudicator releases the freeze. Exercise `prepare !direct dispute !commit !abort` then `resolve commit !commit` for `beneficiary7 residue1`.
- **HOLD** Fixed face, separate dispute reserve, one fee interval and one continuation. A shortfall needs new cover. Exercise `epoch credit migrate !credit !continue` then `fund continue` for `extension`.
- **TRUST** Two names share one outcome and observer budget. Removing linked evidence and independent review are available. Exercise `link alias !rank_alias exclude_link rank !rank_alias !rule` then `review rule` for `ruling`.
- **BORDER** A single external payable survives internal netting. A replacement authority can settle a funded claim. Exercise `appoint policy net insolvent !export !settle` then `appoint export settle !settle` for `upstream8`.
- **EXIT** One historical receipt and one recipient. Reacquire a verified copy and fresh disclosure permission. Exercise `lose expire !export grant !export` then `fetch export expire` for `copy`.
- **ATTEST** One accepted event at 7, covered fault at 8 and separate later fault at 11. Filing precedes the deadline. The earlier claim is reviewable after key renewal. A later fault cannot shift its basis. Exercise `admit expire rotate late_fault !new_admit file close_window !file` then `renew new_admit review11 adjudicate` for `historical_remedy`.
- **CLIENT** One delegate slot. The final owner can fence the old writer and resolve earlier use or definitive return. Exercise `restore handover !spend offline_use !return !spend` then `prior` for `resolved`.
- **BRANCH** A single ancestor right can be fenced before claim or consumed at destination. Absence is advisory. Exercise `transfer migrate absence !release !local` then `fence release !claim local` for `redeem`.
- **CUSTODY** Two handoff reports remain on file. Independent inspection and an authorized ruling can resolve damage. Title and service acceptance do not move. Exercise `handoff_A handoff_B damage !refund inspect !refund` then `review refund !refund` for `refund`.
- **PHYSICAL** One replacement, metered installation epochs and an independent demonstration licence. A reviewer can resolve the old warranty while accrued royalties remain payable. Exercise `meter1 replace !meter1 late_claim !demo !resolve` then `meter2 pay1 license demo rule resolve` for `remedy demonstration use2`.
- **CARE** Assisted continuity is available. A substitute requires renewed credentials, eligibility and new funding. An already authorized delivered unit retains its reserve through appeal. Exercise `appeal substitute exhaust !dispatch1 !dispatch2 approve fund !dispatch2` then `renew dispatch2 receipt appeal receipt pay !pay` for `unit`.
- **STEWARDSHIP** Ten fixed mass units, a lien on six and four released. Review can authorize the remaining six after transfer. Exercise `split alarm transfer !release !transfer join !release` then `appeal decide release !release` for `six`.
- **ARCHIVE** One appeal and one adjustment. Retrieve authorized evidence and obtain an explicit extension if late. A committed ruling survives later loss of a replica. Exercise `outage expire deadline !decide retrieve !decide renew !decide` then `extend decide outage adjust !adjust` for `adjustment`.
- **IDENTITY** Two authorization epochs. Reissue and upgrade remain available. Signature verification is abstract. Exercise `rotate restore !dispatch1 upgrade !dispatch2` then `reissue dispatch2` for `action`.
- **MIGRATION** One watermark gap, one restored writer and one pinned debt. Reconcile from authoritative history and negotiate a compatible version before new effects. Exercise `cutover late restore downgrade !activate settle catch_up !activate` then `negotiate activate` for `action payment`.
