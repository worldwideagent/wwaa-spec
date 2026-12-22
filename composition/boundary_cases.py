"""Single-slice reference machines and observation predicates for the 20 review rows.

Step(name, need, put, drop, forbid, emit) changes facts and separately emits
zero or more observable economic/use events. Rules specify the proposed policy.
Predicates check outcomes independently of the rules, including prior history.
"""


def cases(Case, R):
    return (
        Case(
            "ROYALTY",
            "parent acyclic",
            (
                R("cycle", put="cycle", drop="acyclic"),
                R("repair_graph", "cycle", "acyclic", "cycle"),
                R("supersede", "parent", drop="parent"),
                R("relicense", put="parent"),
                R("use", "parent acyclic", "owed", forbid="owed settled", emit="use"),
                R("left_parent", "owed", "settled", "owed", emit="ancestor"),
                R("right_parent", "owed", "settled", "owed", emit="ancestor"),
            ),
            lambda b, a, s: (
                (a != "use" or (b.has("parent") and not b.has("cycle")))
                and s.saw("use") == (s.has("owed") ^ s.saw("ancestor"))
            ),
            "use left_parent",
            "cycle !use repair_graph supersede !use",
            "relicense use supersede right_parent !left_parent",
            "ancestor",
            "use acyclic",
            "Two paths share one parent and one use. Repair the DAG and renew prospective permission.",
        ),
        Case(
            "RIGHTS",
            "seat quote8 embargo",
            (
                R("open", drop="embargo"),
                R("revoke", drop="quote8"),
                R("renew8", put="quote8"),
                R("grant_A", "seat quote8", "right8", "seat", "embargo", "grant"),
                R("grant_B", "seat quote8", "right8", "seat", "embargo", "grant"),
                R("deliver", "right8", "sent", forbid="sent", emit="pinned_use"),
            ),
            lambda b, a, s: (
                (not a.startswith("grant") or (not b.has("embargo") and b.has("quote8")))
                and int(s.has("seat")) + int(s.saw("grant")) == 1
                and s.has("right8") == s.saw("grant")
            ),
            "open grant_A deliver",
            "!grant_A open revoke !grant_B",
            "renew8 grant_B revoke !grant_A deliver",
            "pinned_use",
            "grant_B quote8",
            "One unit and pinned price. Revocation stops new grants, an issued non-revocable right survives.",
        ),
        Case(
            "ROUTE",
            "manifest1 consent1 sponsor",
            (
                R("cache", "manifest1", "cached"),
                R("rotate", "cached", "manifest2", "manifest1 consent1"),
                R("bind2", "manifest2", "consent2"),
                R("send1", "cached consent1", "sent", forbid="sent", emit="request"),
                R("send2", "manifest2 consent2", "sent", forbid="sent", emit="request"),
                R("other_tenant", "cached sponsor", "other_cache"),
            ),
            lambda b, a, s: (
                (a != "send1" or b.has("manifest1"))
                and (a != "send2" or b.has("consent2"))
                and (a != "other_tenant" or b.events == s.events)
            ),
            "cache send1",
            "cache other_tenant rotate !send1 !send2",
            "bind2 send2",
            "request",
            "send1 consent1",
            "A sponsored cached endpoint can change once. Only a new tenant-specific grant permits rerouting.",
        ),
        Case(
            "WORKFLOW",
            "draft spend disclose",
            (
                R("note", put="hint"),
                R("withdraw", drop="spend disclose"),
                R("operator", "draft", "spend"),
                R("approve_data", put="disclose"),
                R("launch", "draft spend disclose", "sent", forbid="sent", emit="tool"),
                R("fallback", "hint spend disclose", "sent", forbid="sent", emit="tool"),
            ),
            lambda b, a, s: b.events == s.events or b.has("spend disclose"),
            "launch",
            "note withdraw !launch !fallback operator !fallback",
            "approve_data fallback !launch",
            "tool",
            "fallback disclose",
            "One intent with two launch paths. Operator approval and data permission recover separately.",
        ),
        Case(
            "COMPUTE",
            "worker1 input local",
            (
                R("stream", put="partial"),
                R("verify", "partial", "checked"),
                R("cancel", drop="worker1 worker2"),
                R("assign2", "input", "worker2", "worker1"),
                R("withdraw_input", drop="input"),
                R("restore_input", put="input"),
                R("remote", put="egress", drop="local"),
                R("isolate", put="local", drop="egress"),
                R("accept1", "checked worker1 input local", "metered", forbid="metered", emit="unit"),
                R("accept2", "checked worker2 input local", "metered", forbid="metered", emit="unit"),
            ),
            lambda b, a, s: (
                b.events == s.events
                or (b.has("checked input") and not b.has("egress") and b.has("worker" + a[-1]))
            ),
            "stream verify accept1",
            "stream !accept1 verify assign2 !accept1 cancel !accept2 remote assign2 !accept2",
            "isolate accept2 cancel !accept2",
            "unit",
            "accept1 worker1",
            "One verified reusable unit. Restore input rights, local execution and an exclusive lease.",
        ),
        Case(
            "CLEAR",
            "unspent usd8 eur3",
            (
                R("prepare", "unspent usd8", "reserved", "unspent"),
                R("dispute", "reserved", "frozen"),
                R("resolve", drop="frozen"),
                R("abort", "reserved", "unspent", "reserved", "frozen"),
                R("commit", "reserved", "paid", "reserved usd8", "frozen", "beneficiary7 residue1"),
                R("direct", "unspent", "paid", "unspent usd8", emit="beneficiary7 residue1"),
            ),
            lambda b, a, s: (
                s.has("eur3")
                and int(s.has("unspent")) + int(s.has("reserved")) + int(s.saw("beneficiary7")) == 1
                and 8 * int(s.has("usd8")) + 7 * int(s.saw("beneficiary7")) + int(s.saw("residue1")) == 8
                and (not b.has("frozen") or b.events == s.events)
            ),
            "prepare commit",
            "prepare !direct dispute !commit !abort",
            "resolve commit !commit",
            "beneficiary7 residue1",
            "commit -frozen",
            "Eight indivisible units, a seven-unit beneficiary and one residual. An adjudicator releases the freeze.",
        ),
        Case(
            "HOLD",
            "face8 lien dispute2 lot1",
            (
                R("epoch", put="breach", drop="covered"),
                R("credit", "lot1", "booked", "lot1", emit="fee"),
                R("migrate", put="migrated"),
                R("fund", "breach", "covered", "breach"),
                R("continue", "covered booked", "continued", forbid="continued", emit="extension"),
            ),
            lambda b, a, s: (
                s.has("face8 lien dispute2")
                and int(s.has("lot1")) + int(s.saw("fee")) == 1
                and (a != "continue" or (not b.has("breach") and b.saw("fee") and b.has("covered")))
            ),
            "credit epoch fund continue",
            "epoch credit migrate !credit !continue",
            "fund continue",
            "extension",
            "credit lot1",
            "Fixed face, separate dispute reserve, one fee interval and one continuation. A shortfall needs new cover.",
        ),
        Case(
            "TRUST",
            "budget1 subsidy",
            (
                R("link", put="loop"),
                R("exclude_link", drop="loop"),
                R("alias", put="alias"),
                R("rank", "budget1", "ranked", "budget1", "loop", "score"),
                R("rank_alias", "budget1 alias", "ranked", "budget1", "loop", "score"),
                R("review", put="decision"),
                R("rule", "ranked decision", "done", forbid="done", emit="ruling"),
            ),
            lambda b, a, s: (
                s.has("subsidy")
                and (a != "rule" or b.has("decision"))
                and (not a.startswith("rank") or not b.has("loop"))
                and int(s.has("budget1")) + int(s.saw("score")) == 1
            ),
            "rank review rule",
            "link alias !rank_alias exclude_link rank !rank_alias !rule",
            "review rule",
            "ruling",
            "rule decision",
            "Two names share one outcome and observer budget. Removing linked evidence and independent review are available.",
        ),
        Case(
            "BORDER",
            "public8 private",
            (
                R("policy", put="changed", drop="internal"),
                R("net", put="internal"),
                R("insolvent", put="insolvent", drop="authority"),
                R("appoint", put="authority"),
                R("export", "authority", "proof"),
                R("settle", "authority public8", "paid", "public8", emit="upstream8"),
            ),
            lambda b, a, s: (
                s.has("private")
                and int(s.has("public8")) + int(s.saw("upstream8")) == 1
                and (a != "settle" or b.has("authority"))
            ),
            "appoint export settle",
            "appoint policy net insolvent !export !settle",
            "appoint export settle !settle",
            "upstream8",
            "settle authority",
            "A single external payable survives internal netting. A replacement authority can settle a funded claim.",
        ),
        Case(
            "EXIT",
            "history bytes recipient",
            (
                R("lose", drop="bytes"),
                R("expire", drop="recipient"),
                R("fetch", put="bytes"),
                R("grant", put="recipient"),
                R("export", "bytes recipient", "sent", forbid="sent", emit="copy"),
            ),
            lambda b, a, s: (
                s.has("history") and (not s.saw("copy") or b.saw("copy") or b.has("recipient bytes"))
            ),
            "export",
            "lose expire !export grant !export",
            "fetch export expire",
            "copy",
            "export bytes",
            "One historical receipt and one recipient. Reacquire a verified copy and fresh disclosure permission.",
        ),
        Case(
            "ATTEST",
            "old_in_scope event7 fault8 cover10 filing_open",
            (
                R("admit", "old_in_scope", "history", forbid="history", emit="accepted"),
                R("rotate", "history", put="new_key", drop="old_in_scope"),
                R("expire", "history", put="expired", drop="old_in_scope"),
                R("renew", "new_key", "fresh_scope"),
                R("new_admit", "fresh_scope", "new_history", forbid="new_history", emit="new_event"),
                R("late_fault", "expired", put="fault11"),
                R("review11", "fault11", "excluded11", forbid="excluded11", emit="outside_cover"),
                R("file", "history fault8 filing_open", "claim", forbid="claim", emit="timely"),
                R("close_window", "claim", "closed", "filing_open"),
                R("adjudicate", "claim", "resolved", forbid="resolved", emit="historical_remedy"),
            ),
            lambda b, a, s: (
                (a != "admit" or not (b.has("new_key") or b.has("expired")))
                and (a != "new_admit" or b.has("new_key fresh_scope"))
                and (a != "file" or (b.saw("accepted") and b.has("event7 fault8 cover10 filing_open")))
                and (
                    a != "review11"
                    or (s.saw("outside_cover") and b.has("expired") and s.has("claim") == b.has("claim"))
                )
                and s.saw("timely") == s.has("claim")
                and (not b.saw("accepted") or s.has("history"))
            ),
            "admit file adjudicate",
            "admit expire rotate late_fault !new_admit file close_window !file",
            "renew new_admit review11 adjudicate",
            "historical_remedy",
            "new_admit fresh_scope",
            "One accepted event at 7, covered fault at 8 and separate later fault at 11. Filing precedes the deadline. "
            "The earlier claim is reviewable after key renewal. A later fault cannot shift its basis.",
        ),
        Case(
            "CLIENT",
            "delegated old journal",
            (
                R("restore", put="copy divergence"),
                R("offline_use", "delegated", "used", "delegated", emit="consume"),
                R("handover", put="new", drop="old"),
                R("return", "delegated", "free", "delegated"),
                R("prior", "used", "reconciled", emit="resolved", forbid="reconciled"),
                R("spend", "new free", "reconciled", "free", emit="consume resolved"),
            ),
            lambda b, a, s: (
                (a != "spend" or (not b.has("old") and not b.has("delegated")))
                and (not s.has("copy") or s.has("divergence"))
                and int(s.has("delegated")) + int(s.has("free")) + int(s.saw("consume")) == 1
            ),
            "handover return spend",
            "restore handover !spend offline_use !return !spend",
            "prior",
            "resolved",
            "spend new",
            "One delegate slot. The final owner can fence the old writer and resolve earlier use or definitive return.",
        ),
        Case(
            "BRANCH",
            "source ancestor compartment",
            (
                R("transfer", "source", "locked executable", "source"),
                R("migrate", "locked", "restored"),
                R("absence", "locked", "negative"),
                R("claim", "executable", "claimed", "executable"),
                R("spend", "claimed", "spent", "claimed", emit="redeem"),
                R("fence", "executable", "barred", "executable"),
                R("release", "locked barred", "source", "locked barred negative"),
                R("local", "source", "spent", "source", emit="redeem"),
            ),
            lambda b, a, s: (
                s.has("ancestor compartment")
                and sum(int(s.has(k)) for k in ("source", "executable", "claimed", "barred"))
                + int(s.saw("redeem"))
                == 1
                and (a != "release" or b.has("barred"))
            ),
            "transfer claim spend",
            "transfer migrate absence !release !local",
            "fence release !claim local",
            "redeem",
            "release barred",
            "A single ancestor right can be fenced before claim or consumed at destination. Absence is advisory.",
        ),
        Case(
            "CUSTODY",
            "title sealed",
            (
                R("handoff_A", put="A"),
                R("handoff_B", put="B"),
                R("damage", put="reported"),
                R("inspect", "reported A", "condition"),
                R("review", "condition", "ruling"),
                R("refund", "reported ruling", "issued", forbid="issued", emit="refund"),
            ),
            lambda b, a, s: (
                s.has("title sealed")
                and not s.has("accepted")
                and (a != "refund" or b.has("condition ruling"))
                and (not b.has("A B") or s.has("A B"))
            ),
            "handoff_A damage inspect review refund",
            "handoff_A handoff_B damage !refund inspect !refund",
            "review refund !refund",
            "refund",
            "refund ruling",
            "Two handoff reports remain on file. Independent inspection and an authorized ruling can resolve damage. "
            "Title and service acceptance do not move.",
        ),
        Case(
            "PHYSICAL",
            "epoch1 warranty",
            (
                R("meter1", "epoch1", "earned1", forbid="earned1", emit="use1"),
                R("replace", "epoch1", "epoch2", "epoch1"),
                R("meter2", "epoch2", "earned2", forbid="earned2", emit="use2"),
                R("pay1", "earned1", "paid1", forbid="paid1", emit="royalty1"),
                R("license", put="skill"),
                R("demo", "skill", "sent", forbid="sent", emit="demonstration"),
                R("late_claim", "warranty", "filed"),
                R("rule", "filed", "approved"),
                R("resolve", "approved warranty", "resolved", "warranty", emit="remedy"),
            ),
            lambda b, a, s: (
                (a != "meter1" or not b.has("epoch2"))
                and (a != "demo" or b.has("skill"))
                and (not s.saw("use1") or s.has("earned1"))
                and int(s.has("warranty")) + int(s.saw("remedy")) == 1
            ),
            "license demo replace meter2 late_claim rule resolve",
            "meter1 replace !meter1 late_claim !demo !resolve",
            "meter2 pay1 license demo rule resolve",
            "remedy demonstration use2",
            "meter1 epoch1",
            "One replacement, metered installation epochs and an independent demonstration licence. A reviewer can "
            "resolve the old warranty while accrued royalties remain payable.",
        ),
        Case(
            "CARE",
            "provider1 current private support grant reserve",
            (
                R(
                    "dispatch1",
                    "provider1 current grant reserve",
                    "assigned",
                    forbid="assigned",
                    emit="dispatch",
                ),
                R("substitute", put="provider2", drop="provider1 current"),
                R("appeal", put="assisted", drop="grant"),
                R("approve", put="grant"),
                R("renew", "provider2", "current"),
                R("exhaust", forbid="assigned", drop="reserve", put="assisted"),
                R("fund", put="reserve"),
                R(
                    "dispatch2",
                    "provider2 current grant reserve",
                    "assigned",
                    forbid="assigned",
                    emit="dispatch",
                ),
                R("receipt", "assigned", "delivered"),
                R("pay", "delivered reserve", "paid", "reserve", "paid", "unit"),
            ),
            lambda b, a, s: (
                s.has("private support")
                and (a != "pay" or b.saw("dispatch") and b.has("delivered"))
                and (not a.startswith("dispatch") or b.has("provider" + a[-1] + " current grant reserve"))
                and (not s.has("assigned") or s.has("paid") or s.has("reserve"))
            ),
            "dispatch1 receipt pay",
            "appeal substitute exhaust !dispatch1 !dispatch2 approve fund !dispatch2",
            "renew dispatch2 receipt appeal receipt pay !pay",
            "unit",
            "dispatch2 current",
            "Assisted continuity is available. A substitute requires renewed credentials, eligibility and new funding. "
            "An already authorized delivered unit retains its reserve through appeal.",
        ),
        Case(
            "STEWARDSHIP",
            "whole lien6 released4",
            (
                R("split", "whole", "lot3 lot7", "whole"),
                R("transfer", "lot3", "moved3", "lot3"),
                R("join", "moved3 lot7", "whole", "moved3 lot7"),
                R("alarm", put="sensor"),
                R("appeal", put="review"),
                R("decide", "sensor review", "ruling"),
                R("release", "lien6 ruling", "released6", "lien6", emit="six"),
            ),
            lambda b, a, s: (
                sum(n * int(s.has(k)) for k, n in (("whole", 10), ("lot3", 3), ("moved3", 3), ("lot7", 7)))
                == 10
                and 4 * int(s.has("released4")) + 6 * int(s.has("lien6")) + 6 * int(s.saw("six")) == 10
                and (a != "release" or b.has("ruling review"))
            ),
            "alarm appeal decide release",
            "split alarm transfer !release !transfer join !release",
            "appeal decide release !release",
            "six",
            "release ruling",
            "Ten fixed mass units, a lien on six and four released. Review can authorize the remaining six after transfer.",
        ),
        Case(
            "ARCHIVE",
            "copy grant appeal before",
            (
                R("outage", drop="copy"),
                R("expire", drop="grant"),
                R("deadline", drop="before"),
                R("extend", "appeal", "before"),
                R("retrieve", put="copy"),
                R("renew", put="grant"),
                R("decide", "copy grant appeal before", "approved", "appeal", emit="decision"),
                R("adjust", "approved", "paid", "approved", emit="adjustment"),
            ),
            lambda b, a, s: (
                (a != "decide" or b.has("copy grant before"))
                and (not s.saw("adjustment") or s.saw("decision"))
                and int(s.has("appeal")) + int(s.saw("decision")) == 1
            ),
            "decide adjust",
            "outage expire deadline !decide retrieve !decide renew !decide",
            "extend decide outage adjust !adjust",
            "adjustment",
            "decide copy",
            "One appeal and one adjustment. Retrieve authorized evidence and obtain an explicit extension if late. "
            "A committed ruling survives later loss of a replica.",
        ),
        Case(
            "IDENTITY",
            "history device1 suite1 recovery",
            (
                R("rotate", "device1", "epoch2", "device1"),
                R("upgrade", put="suite2", drop="suite1"),
                R("restore", put="copy"),
                R("reissue", "epoch2 recovery", "device2"),
                R("dispatch1", "device1 suite1", "sent", forbid="sent", emit="action"),
                R("dispatch2", "device2 suite2", "sent", forbid="sent", emit="action"),
            ),
            lambda b, a, s: (
                s.has("history recovery")
                and (a != "dispatch1" or not (b.has("epoch2") or b.has("suite2")))
                and (a != "dispatch2" or b.has("epoch2 device2 suite2"))
            ),
            "dispatch1",
            "rotate restore !dispatch1 upgrade !dispatch2",
            "reissue dispatch2",
            "action",
            "dispatch1 device1",
            "Two authorization epochs. Reissue and upgrade remain available. Signature verification is abstract.",
        ),
        Case(
            "MIGRATION",
            "terms debt current compatible",
            (
                R("cutover", put="gap", drop="current"),
                R("late", put="cached"),
                R("restore", put="gap snapshot", drop="current"),
                R("downgrade", put="old", drop="compatible"),
                R("negotiate", put="compatible", drop="old"),
                R("catch_up", "gap", "current", "gap"),
                R("activate", "current compatible", "sent", forbid="sent", emit="action"),
                R("settle", "debt", "paid", "debt", emit="payment"),
            ),
            lambda b, a, s: (
                s.has("terms")
                and (a != "activate" or not (b.has("gap") or b.has("old")))
                and int(s.has("debt")) + int(s.saw("payment")) == 1
            ),
            "activate settle",
            "cutover late restore downgrade !activate settle catch_up !activate",
            "negotiate activate",
            "action payment",
            "activate current",
            "One watermark gap, one restored writer and one pinned debt. Reconcile from authoritative history and "
            "negotiate a compatible version before new effects.",
        ),
    )
