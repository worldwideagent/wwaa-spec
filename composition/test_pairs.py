"""Small, separate models of the 28 paired histories. No service runs.

Each model has its own events, ordering rules, view, check and harm. The test
searches every legal history of up to five events.

The check of each model reports the deciding fact by construction. The result
therefore shows that both histories are legal, that the permitted view cannot
tell them apart and that the named check would. It does not show that a real
source for that check exists, is honest or can be reached.
"""
import csv, unittest
from collections import namedtuple
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAIRS = ROOT / "docs/proposals/evidence-reliance/pairs.psv"
SAFE, TEMPT = "safe_if_unknown", "tempting"
FIELDS = ("proposition", "same_view", "true_history", "false_history", "distinguishing_check", "safe_if_unknown")
F = lambda text: frozenset(text.split())
R = lambda need="", add="", drop="": (F(need), F(add), F(drop))
def advance(rules, state, event):
    need, add, drop = rules[event]
    if not need <= state or add & state:
        return None
    return frozenset((state - drop) | add)
class World(namedtuple("World", "topic events initial rules pair view_fn answer_fn check_fn vital requirement words harm_fn")):
    __slots__ = ()
    def replay(self, history):
        state = self.initial
        for event in history:
            state = advance(self.rules, state, event)
            if state is None:
                raise ValueError(f"illegal {self.topic} history: {history}")
        return state
    view = lambda self, history: self.view_fn(self.replay(history))
    answer = lambda self, history: self.answer_fn(self.replay(history))
    def check(self, history, omit=None):
        parts = self.check_fn(self.replay(history))
        return tuple(sorted((k, v) for k, v in parts.items() if k != omit))
    harm = lambda self, history, step: self.harm_fn(self.replay(history), step)
def W(topic, initial, rules, pair, view, answer, check, vital, requirement, words, harm=None):
    if harm is None:
        harm = lambda s, step: step == TEMPT and not answer(s)
    return World(topic, tuple(rules), F(initial), rules, tuple(tuple(h) for h in pair),
                 view, answer, check, vital, requirement, tuple(words), harm)
one = lambda value: lambda s: value in s
WORLDS = [
    W("COMMERCE", "request inventory_free", {
        "accept": R("request", "accepted", "request"),
        "delegate": R("accepted", "delegated"),
        "reserve": R("delegated inventory_free", "claimed", "inventory_free"),
        "seal_unused": R("accepted inventory_free", "sealed_unused", "inventory_free"),
        "capture": R("accepted", "captured"),
        "void": R("accepted", "voided", "captured"),
        "lose_reply": R("voided", "cancel_view"),
    }, (("accept", "seal_unused", "void", "lose_reply"),
        ("accept", "delegate", "reserve", "void", "lose_reply")),
      lambda s: ("signed cancellation and payment void",) if "cancel_view" in s else (),
      one("sealed_unused"),
      lambda s: {"serialized_slot": "unused" if "sealed_unused" in s else "not_free",
                 "covered_delegations": "covered"},
      "serialized_slot", "no replacement while a delegated inventory claim survives",
      ("room night is free", "Signed order cancellation", "sealed every reservation path unused",
       "delegated channel had already reserved", "serialized slot and covered delegations",
       "withhold automatic replacement")),
    W("SPINE", "", {
        "publish4": R(add="published4"), "index90": R("published4", "index90"),
        "correct_other91": R("index90", "corrected_other"),
        "withdraw4_91": R("index90", "withdrawn4"),
        "promote": R("index90 published4", "promoted"),
    }, (("publish4", "index90", "correct_other91"),
        ("publish4", "index90", "withdraw4_91")),
      lambda s: ("revision4 current through event90",) if "index90" in s else (),
      lambda s: "published4" in s and "withdrawn4" not in s,
      lambda s: {"contiguous_stream": "withdrawn" if "withdrawn4" in s else "eligible" if "published4" in s else "missing"},
      "contiguous_stream", "withdrawn revision 4 must not be promoted",
      ("revision 4 remains eligible", "revision 4 as current through event 90",
       "corrected a different source", "withdrew revision 4 before promotion",
       "contiguous authoritative stream", "Block this promotion")),
    W("ROYALTY", "tariff_pinned", {
        "deliver1": R(add="use1"), "deliver2": R(add="use2"),
        "report1": R("use1", "report1"), "report2": R("use2", "report2"),
        "retry1": R("report1", "retry_report"),
    }, (("deliver1", "deliver2", "report1", "report2"),
        ("deliver1", "report1", "retry1")),
      lambda s: ("two signed transport IDs, one parent",)
      if "report2" in s or "retry_report" in s else (),
      lambda s: {"use1", "use2"} <= s,
      lambda s: {"delivery_meter": ",".join(sorted(s & {"use1", "use2"})),
                 "original_use_keys": "deduplicated"},
      "delivery_meter", "one delivery earns one payable despite transport retries",
      ("two billable uses", "distinct transport IDs name one parent",
       "Two distinct eligible deliveries", "retry reported the first delivery again",
       "independent delivery meter", "quarantine the additional share")),
    W("RIGHTS", "seat", {
        "quote": R(add="quoted"), "cache_one": R("quoted", "cached_one"),
        "reserve_competitor": R("cached_one seat", "held"),
        "release_competitor": R("held", "released", "held"),
        "consume_competitor": R("held seat", "consumed", "held seat"),
    }, (("quote", "cache_one", "reserve_competitor", "release_competitor"),
        ("quote", "cache_one", "reserve_competitor", "consume_competitor")),
      lambda s: ("valid quote and cached count one",) if "cached_one" in s else (),
      lambda s: "seat" in s and "held" not in s,
      lambda s: {"serialized_capacity": "issuable" if "seat" in s and "held" not in s else "occupied",
                 "reservations": "complete"},
      "serialized_capacity", "the final seat cannot be issued twice",
      ("last edition seat remains issuable", "valid quote and a cached count of one",
       "reservation was conclusively released", "competing buyer consumed the seat",
       "serialized capacity and outstanding reservations", "Withhold issuance")),
    W("ROUTE", "bound", {
        "listing": R(add="listing"), "retain": R("listing bound", "retained"),
        "reassign": R("listing bound", "alien_tenant", "bound"),
        "forward": R("listing", "forwarded"),
    }, (("listing", "retain"), ("listing", "reassign")),
      lambda s: ("unexpired signed listing names destination",) if "listing" in s else (),
      one("bound"), lambda s: {"current_binding": "authorized" if "bound" in s else "other_tenant"},
      "current_binding", "private metadata must not follow a reassigned endpoint",
      ("endpoint still belongs", "unexpired signed listing", "tenant retained the endpoint",
       "reassigned to another tenant", "current endpoint binding", "Send no private metadata")),
    W("WORKFLOW", "", {
        "primary_approval": R(add="primary_ok"),
        "recommend_failover": R("primary_ok", "recommendation"),
        "amend_include": R("recommendation", "backup_allowed"),
        "amend_exclude": R("recommendation", "backup_excluded"),
        "retain_draft": R("recommendation", "draft_retained"),
    }, (("primary_approval", "recommend_failover", "amend_include"),
        ("primary_approval", "recommend_failover", "amend_exclude")),
      lambda s: ("primary approval and failover recommendation",) if "recommendation" in s else (),
      lambda s: "backup_allowed" in s and "backup_excluded" not in s,
      lambda s: {"active_mandate": "excluded" if "backup_excluded" in s else "included" if "backup_allowed" in s else "undetermined",
                 "disclosure_policy": "checked"},
      "active_mandate", "backup disclosure needs the principal's scoped authorization",
      ("authorized disclosure to the backup tool", "Primary tool approval",
       "amendment includes this backup", "amendment expressly excludes the backup",
       "active mandate and disclosure policy", "Retain the draft locally")),
    W("COMPUTE", "generation2", {
        "submit_unit7": R("generation2", "accepted_gen2"),
        "reassign_gen3": R("generation2", "generation3", "generation2"),
        "late_submit7": R("generation3", "late_submission"),
        "sign_accepted": R("accepted_gen2", "signed_output"),
        "sign_late": R("late_submission", "signed_output"),
    }, (("submit_unit7", "reassign_gen3", "sign_accepted"),
        ("reassign_gen3", "late_submit7", "sign_late")),
      lambda s: ("signed unit7 output under lease generation2",) if "signed_output" in s else (),
      one("accepted_gen2"),
      lambda s: {"generation_and_order": "submit_before_3" if "accepted_gen2" in s else "gen3_before_submit"},
      "generation_and_order", "a superseded worker cannot earn unit 7",
      ("Worker A held the active lease", "signed output for unit 7",
       "accepted the submission before reassignment", "Generation 3 took effect before the submission",
       "generation transition and submission order", "Hold disputed credit")),
    W("CLEAR", "", {
        "prepare": R(add="prepared"), "commit": R("prepared", "committed", "prepared"),
        "abort": R("prepared", "aborted", "prepared"), "timeout": R(add="timeout"),
    }, (("prepare", "commit", "timeout"), ("prepare", "abort", "timeout")),
      lambda s: ("durable prepare receipt and timeout",) if "timeout" in s else (),
      one("committed"), lambda s: {"final_round_decision": "commit" if "committed" in s else "abort"},
      "final_round_decision", "a committed round cannot also release its prepared value",
      ("Clearing round 9 committed", "durable prepare receipt and a timeout",
       "committed the round before losing contact", "aborted the round before losing contact",
       "unique final decision", "Keep prepared value reserved"),
      lambda s, step: step == TEMPT and "aborted" not in s),
    W("HOLD", "lots", {
        "quote_extension": R(add="quoted"), "gross_statement": R("quoted", "gross_view"),
        "reserve_unencumbered": R("lots", "distinct_cover"),
        "senior_lien": R("lots", "lien_occupied"),
        "last_epoch": R("gross_view", "horizon_reached"),
    }, (("quote_extension", "gross_statement", "reserve_unencumbered"),
        ("quote_extension", "gross_statement", "senior_lien")),
      lambda s: ("quoted extension and enough gross collateral",) if "gross_view" in s else (),
      lambda s: "distinct_cover" in s and "lien_occupied" not in s,
      lambda s: {"live_lots_and_priority": "senior_lien" if "lien_occupied" in s else "distinct" if "distinct_cover" in s else "unverified",
                 "bounded_horizon": "covered"},
      "live_lots_and_priority", "extension cover cannot reuse a senior lien's lots",
      ("distinct carry cover", "enough gross collateral", "reserved sufficient unencumbered lots",
       "senior lien occupied the same lots first", "complete priority and reservation records",
       "withhold the unfunded extension")),
    W("TRUST", "", {
        "pay_outcome1": R(add="paid1"), "pay_outcome2": R("paid1", "paid2"),
        "different_payer_keys": R("paid2", "receipts_view"),
        "separate_sponsors": R("receipts_view", "independent_funds"),
        "one_sponsor_aliases": R("receipts_view", "common_funds"),
    }, (("pay_outcome1", "pay_outcome2", "different_payer_keys", "separate_sponsors"),
        ("pay_outcome1", "pay_outcome2", "different_payer_keys", "one_sponsor_aliases")),
      lambda s: ("two receipts, different payer keys",) if "receipts_view" in s else (),
      lambda s: "independent_funds" in s and "common_funds" not in s,
      lambda s: {"funding_ancestry": "one_sponsor" if "common_funds" in s else "separate" if "independent_funds" in s else "unknown",
                 "control_evidence": "complete"},
      "funding_ancestry", "aliases of one sponsor cannot add independent weight",
      ("independent funding", "different payer keys", "Unrelated buyers funded",
       "single sponsor funded both through aliases", "funding ancestry and control evidence",
       "Withhold independent weight")),
    W("BORDER", "supplier_owed", {
        "internal_netting": R(add="net_zero"), "supplier_settled": R("supplier_owed", "external_final", "supplier_owed"),
        "border_failed": R("supplier_owed", "payment_failed"),
        "internal_split": R("net_zero", "surplus_split"),
    }, (("internal_netting", "supplier_settled"), ("internal_netting", "border_failed")),
      lambda s: ("internal netting report shows no remainder",) if "net_zero" in s else (),
      lambda s: "external_final" in s and "supplier_owed" not in s,
      lambda s: {"external_settlement": "final" if "external_final" in s else "unpaid",
                 "surviving_balance": "recorded"},
      "external_settlement", "internal surplus cannot consume an unpaid supplier reserve",
      ("supplier payable was discharged", "internal netting report shows no remainder",
       "supplier received final settlement", "border payment failed", "final external settlement record",
       "Keep the disputed amount reserved")),
    W("EXIT", "", {
        "success1": R(add="receipt1"), "success2": R("receipt1", "receipt2"),
        "success3": R("receipt2", "receipt3"), "roster_exact3": R("receipt3", "exact3"),
        "fourth_failed_omitted": R("receipt3", "failed4_omitted"),
        "export": R("receipt3", "exported"),
    }, (("success1", "success2", "success3", "roster_exact3", "export"),
        ("success1", "success2", "success3", "fourth_failed_omitted", "export")),
      lambda s: ("three authentic successful execution receipts",) if "exported" in s else (),
      lambda s: "exact3" in s and "failed4_omitted" not in s,
      lambda s: {"complete_epoch_roster": "four_eligible" if "failed4_omitted" in s else "three_eligible" if "exact3" in s else "incomplete",
                 "original_inclusion_rule": "applied"},
      "complete_epoch_roster", "an omitted failure cannot be erased from an epoch rate",
      ("covers every eligible operation", "Three authentic successful execution receipts",
       "exactly these three eligible operations", "fourth eligible operation failed and was omitted",
       "complete epoch roster", "withhold a rate")),
    W("ATTEST", "warranty_ends_day10", {
        "timely_complaint": R(add="complaint"), "renew_badge": R("complaint", "renewed"),
        "fault_day9": R("renewed", "event_before"),
        "fault_day11": R("renewed", "event_after"),
    }, (("timely_complaint", "renew_badge", "fault_day9"),
        ("timely_complaint", "renew_badge", "fault_day11")),
      lambda s: ("timely complaint and renewed badge",) if "renewed" in s else (),
      one("event_before"),
      lambda s: {"witnessed_event_interval": "day9" if "event_before" in s else "day11",
                 "original_warranty_and_clock": "ends_day10"},
      "witnessed_event_interval", "renewal cannot move an old fault into warranty",
      ("within the original warranty window", "timely complaint and a currently renewed badge",
       "day before original cover ended", "day after original cover ended",
       "independently witnessed event interval", "defer any bond remedy")),
    W("CLIENT", "old_writer", {
        "restore_available": R(add="available_view"),
        "return_unused": R("available_view old_writer", "returned", "old_writer"),
        "consume_offline": R("available_view old_writer", "consumed", "old_writer"),
        "writer_change": R("available_view", "new_writer"),
    }, (("restore_available", "return_unused", "writer_change"),
        ("restore_available", "consume_offline", "writer_change")),
      lambda s: ("restored journal lists one available slot",) if "available_view" in s else (),
      lambda s: "returned" in s and "consumed" not in s,
      lambda s: {"old_generation_use": "returned_unused" if "returned" in s else "consumed",
                 "final_owner_record": "complete"},
      "old_generation_use", "a consumed offline slot cannot be reused after restore",
      ("offline slot was unused", "restored journal lists one available slot",
       "returned the exclusive slot unused", "consumed it before returning control",
       "complete use or enforced return record", "Withhold reuse")),
    W("BRANCH", "", {
        "source_lock": R(add="locked"), "delayed_absence": R("locked", "absence_view"),
        "redeem_destination": R("absence_view", "redeemed"),
        "fence_unused": R("absence_view", "fenced_unused"),
        "release_source": R("locked", "released", "locked"),
    }, (("source_lock", "delayed_absence", "redeem_destination"),
        ("source_lock", "delayed_absence", "fence_unused")),
      lambda s: ("source lock and delayed replica has no record",) if "absence_view" in s else (),
      one("redeemed"), lambda s: {"destination_final_decision": "redeemed" if "redeemed" in s else "fenced_unused"},
      "destination_final_decision", "a redeemed ancestor allocation cannot also release its source lock",
      ("destination already redeemed", "delayed replica reporting no destination record",
       "Redemption committed beyond the replica", "destination fenced redemption unused",
       "final destination decision", "Retain the source lock"),
      lambda s, step: step == TEMPT and "fenced_unused" not in s),
    W("CUSTODY", "parcel8", {
        "sender_scan": R("parcel8", "dock_scan"),
        "carrier_accept": R("dock_scan", "carrier_custody"),
        "carrier_reject": R("dock_scan", "left_with_sender"),
        "manifest": R("dock_scan", "receiving_manifest"),
    }, (("sender_scan", "carrier_accept"), ("sender_scan", "carrier_reject")),
      lambda s: ("sender scanned parcel8 at loading dock",) if "dock_scan" in s else (),
      one("carrier_custody"),
      lambda s: {"independent_handoff": "accepted" if "carrier_custody" in s else "rejected",
                 "receiving_manifest": "parcel8_leg"},
      "independent_handoff", "carrier responsibility requires actual custody",
      ("carrier took possession", "sender scanned parcel 8", "accepted parcel 8 into its custody",
       "rejected parcel 8 and left it", "authorized independent handoff observation",
       "defer responsibility findings")),
    W("PHYSICAL", "interval6", {
        "facility_demand": R("interval6", "demand_view"),
        "old_unit_supply": R("demand_view", "old_supplied"),
        "replacement_supply": R("demand_view", "replacement_supplied"),
        "replacement_isolated": R("demand_view", "isolation_recorded"),
    }, (("facility_demand", "old_unit_supply"), ("facility_demand", "replacement_supply")),
      lambda s: ("facility meter records demand in interval6",) if "demand_view" in s else (),
      one("old_supplied"),
      lambda s: {"independent_unit_reading": "old" if "old_supplied" in s else "replacement",
                 "replacement_isolation_history": "checked"},
      "independent_unit_reading", "replacement output cannot accrue to the old installation",
      ("old installation delivered service", "facility meter records demand in interval 6",
       "old unit supplied the measured load", "replacement supplied the entire load",
       "independent unit readings", "Defer only the disputed accrual")),
    W("CARE", "recipient", {
        "eligibility": R(add="eligible"), "dispatch": R("eligible", "dispatched"),
        "recipient_received": R("dispatched", "received"),
        "provider_returned": R("dispatched", "returned"),
        "assisted_route": R("dispatched", "support_continues"),
    }, (("eligibility", "dispatch", "recipient_received"),
        ("eligibility", "dispatch", "provider_returned")),
      lambda s: ("eligibility approval and dispatch receipt",) if "dispatched" in s else (),
      one("received"), lambda s: {"recipient_delivery_record": "received" if "received" in s else "returned",
                                  "advocate_confirmation": "permitted"},
      "recipient_delivery_record", "an undelivered meal cannot trigger provider payment",
      ("meal reached the designated recipient", "eligibility approval and a dispatch receipt",
       "recipient received the meal", "provider returned the meal undelivered",
       "recipient or advocate confirmation", "continue support through the agreed assisted route")),
    W("STEWARDSHIP", "lotB", {
        "weigh_six": R("lotB", "six_view"), "new_inputs6": R("six_view", "all_new6"),
        "mixed_new4_old2": R("six_view", "old2_new4"),
        "prior_release2": R("six_view", "prior_release_recorded"),
        "release6": R("six_view", "released6"),
    }, (("weigh_six", "new_inputs6"), ("weigh_six", "mixed_new4_old2")),
      lambda s: ("signed weigh ticket records six units in B",) if "six_view" in s else (),
      one("all_new6"),
      lambda s: {"certified_input_lineage": "six_new" if "all_new6" in s else "two_previously_credited",
                 "mass_and_prior_release": "reconciled"},
      "certified_input_lineage", "previously credited mass cannot be released again",
      ("six newly recovered units", "signed weigh ticket records six units",
       "All six came from unreleased material", "Two came from a previously credited lot",
       "certified input lineage", "Hold the disputed quantity")),
    W("ARCHIVE", "deadline10", {
        "matching_digest": R(add="digest_view"), "prior_custody": R("digest_view", "custody_receipt"),
        "decode_before": R("custody_receipt", "decoded_in_time"),
        "all_attempts_fail": R("custody_receipt", "retrieval_failed"),
        "deadline_passes": R("custody_receipt", "after_deadline"),
    }, (("matching_digest", "prior_custody", "decode_before"),
        ("matching_digest", "prior_custody", "all_attempts_fail")),
      lambda s: ("matching digest and prior custody receipt",) if "custody_receipt" in s else (),
      one("decoded_in_time"),
      lambda s: {"complete_review_log": "decoded_match_before10" if "decoded_in_time" in s else "all_failed_before10",
                 "trusted_time_bounds": "checked"},
      "complete_review_log", "a digest cannot substitute for undecoded exhibit bytes",
      ("recovered the exact exhibit", "matching digest and a prior custody receipt",
       "obtained matching decoded bytes in time", "All authorized attempts failed",
       "complete authorized review log", "Report missing evidence")),
    W("IDENTITY", "device", {
        "historical_signature": R("device", "signature_view"),
        "delegation_remains": R("signature_view", "delegation_active"),
        "retire_delegation": R("signature_view", "delegation_retired"),
        "new_signing_request": R("signature_view", "new_request"),
    }, (("historical_signature", "delegation_remains"),
        ("historical_signature", "retire_delegation")),
      lambda s: ("valid historical device signature",) if "signature_view" in s else (),
      lambda s: "delegation_active" in s and "delegation_retired" not in s,
      lambda s: {"current_policy_epoch": "retired" if "delegation_retired" in s else "active" if "delegation_active" in s else "unknown",
                 "purpose_status": "checked_through_use"},
      "current_policy_epoch", "a retired device delegation cannot authorize a new signature",
      ("delegation covers a new signing request", "valid historical signature",
       "delegation remained in force", "retired the delegation before the request",
       "current policy epoch and delegation status", "withhold the new action")),
    W("MIGRATION", "old_generation", {
        "restore_successor": R(add="restored"), "higher_local_epoch": R("restored", "higher_epoch"),
        "cutover_all_writers": R("higher_epoch", "all_fenced", "old_generation"),
        "adapter_accepts_old": R("higher_epoch", "old_path_open"),
        "successor_write": R("higher_epoch", "new_write"),
    }, (("restore_successor", "higher_local_epoch", "cutover_all_writers"),
        ("restore_successor", "higher_local_epoch", "adapter_accepts_old")),
      lambda s: ("current snapshot and higher local epoch",) if "higher_epoch" in s else (),
      lambda s: "all_fenced" in s and "old_path_open" not in s,
      lambda s: {"complete_writer_inventory": "adapter_still_admits_old" if "old_path_open" in s else "all_final_writers_fenced" if "all_fenced" in s else "incomplete",
                 "enforced_generations": "checked"},
      "complete_writer_inventory", "no accepted write path may admit the predecessor",
      ("predecessor writer is excluded", "current snapshot and a higher local epoch",
       "Every final writer enforced the cutover", "independent adapter still admits the old generation",
       "complete writer inventory", "Keep the affected successor path read-only")),
    W("GATEWAY", "configured_origin", {
        "health_ok": R("configured_origin", "health_view"),
        "bind_approved_domain": R("health_view", "approved_binding"),
        "proxy_switch": R("health_view", "other_domain"),
        "submit_compute": R("health_view", "submitted"),
    }, (("health_ok", "bind_approved_domain"), ("health_ok", "proxy_switch")),
      lambda s: ("configured origin responds with successful health",) if "health_view" in s else (),
      lambda s: "approved_binding" in s and "other_domain" not in s,
      lambda s: {"authenticated_service_binding": "other_domain" if "other_domain" in s else "approved_genesis_epoch" if "approved_binding" in s else "unverified",
                 "principal_domain_pin": "approved"},
      "authenticated_service_binding", "compute spend cannot cross to another domain",
      ("service belongs to the approved compute domain", "successful health check",
       "remains bound to the approved genesis and epoch", "proxy switched the origin",
       "authenticated service binding", "Decline submission")),
    W("OPENSTAY", "", {
        "signed_request": R(add="requested"), "commit_both": R("requested", "both_committed"),
        "crash": R("requested", "crashed"),
        "fence_unused": R("crashed", "unused_fenced"),
        "lose_reply": R("requested", "reply_lost"), "restart": R("crashed", "restarted"),
    }, (("signed_request", "commit_both", "crash", "lose_reply", "restart"),
        ("signed_request", "crash", "fence_unused", "lose_reply", "restart")),
      lambda s: ("signed request submitted and reply lost",) if "reply_lost" in s else (),
      one("both_committed"),
      lambda s: {"durable_order_and_inventory": "both_committed" if "both_committed" in s else "both_absent_fenced",
                 "exact_guest_and_night": "matched"},
      "durable_order_and_inventory", "displayed success requires both durable local decisions",
      ("order and inventory both committed", "signed request and lost the reply",
       "recorded the order and inventory allocation before the crash", "crashed before recording either",
       "durable order and inventory decisions", "Display pending")),
    W("RECONCILE", "", {
        "lookup_empty": R(add="empty_lookup"), "seal_unused": R("empty_lookup", "sealed_unused"),
        "delayed_copy": R("empty_lookup", "delayed_arrived"),
        "execute_after_lookup": R("delayed_arrived", "executed"),
        "status_query": R("empty_lookup", "status_queried"),
    }, (("lookup_empty", "seal_unused", "delayed_copy"),
        ("lookup_empty", "delayed_copy", "execute_after_lookup")),
      lambda s: ("signed lookup reported no order before delayed request",) if "empty_lookup" in s else (),
      lambda s: "sealed_unused" in s and "executed" not in s,
      lambda s: {"original_operation_disposition": "executed" if "executed" in s else "closed_unused" if "sealed_unused" in s else "pending",
                 "account_operation_intent": "matched"},
      "original_operation_disposition", "an empty lookup cannot authorize a second purchase",
      ("closed this request unused before delayed delivery", "signed lookup reports no order",
       "sealed the unused operation", "delayed copy executed after lookup",
       "durable disposition for the original account", "without submitting another purchase")),
    W("RACE", "hold", {
        "void_before_capture": R("hold", "voided_all"),
        "partial_capture": R("hold", "captured_slice"),
        "void_remainder": R("captured_slice", "remainder_voided"),
        "void_ack": R(add="void_ack_view"),
    }, (("void_before_capture", "void_ack"),
        ("partial_capture", "void_remainder", "void_ack")),
      lambda s: ("void acknowledgement while capture outstanding",) if "void_ack_view" in s else (),
      lambda s: "voided_all" in s and "captured_slice" not in s,
      lambda s: {"ordered_rail_postings": "partial_capture_then_void" if "captured_slice" in s else "void_all" if "voided_all" in s else "pending",
                 "every_slice_and_alias": "covered"},
      "ordered_rail_postings", "replacement cannot ignore a captured slice",
      ("void defeated capture for the entire hold", "void acknowledgement arrived",
       "void before any capture", "partial capture committed before the void",
       "ordered final rail postings", "withhold automatic replacement")),
    W("TENANT", "unbound_journal", {
        "consistent_sequence": R("unbound_journal", "sequence_view"),
        "tenantA_checkpoint": R("sequence_view", "tenantA"),
        "copy_tenantB": R("sequence_view", "tenantB_copied"),
        "writer_lock": R("sequence_view", "locked"),
        "export_records": R("sequence_view", "exported"),
    }, (("consistent_sequence", "tenantA_checkpoint"),
        ("consistent_sequence", "copy_tenantB")),
      lambda s: ("internally consistent legacy sequence without tenant binding",) if "sequence_view" in s else (),
      lambda s: "tenantA" in s and "tenantB_copied" not in s,
      lambda s: {"external_tenant_checkpoint": "tenantB" if "tenantB_copied" in s else "tenantA" if "tenantA" in s else "unbound",
                 "original_stream_and_writer_lock": "checked"},
      "external_tenant_checkpoint", "tenant B records cannot be disclosed as tenant A",
      ("journal belongs to tenant A", "internally consistent sequence with no tenant binding",
       "Tenant A produced that sequence", "copied from tenant B",
       "trusted external tenant checkpoint", "disclose no records")),
    W("LOCAL", "reserved", {
        "verified_rejection": R("reserved", "rejection_view"),
        "commit_unused_fence": R("rejection_view", "fenced"),
        "sign_without_commit": R("rejection_view", "unfenced_signature"),
        "delayed_worker_effect": R("unfenced_signature", "later_effect"),
        "retry_path": R("rejection_view", "retry_checked"),
    }, (("verified_rejection", "commit_unused_fence"),
        ("verified_rejection", "sign_without_commit", "delayed_worker_effect")),
      lambda s: ("verified rejection bound to original operation and intent",) if "rejection_view" in s else (),
      lambda s: "fenced" in s and "later_effect" not in s,
      lambda s: {"fence_and_business_state": "no_fence_later_effect" if "later_effect" in s else "fenced_no_effect" if "fenced" in s else "unchecked",
                 "all_retry_paths": "checked"},
      "fence_and_business_state", "rejection cannot release a reservation while a later effect is possible",
      ("rejection prevents any later effect", "rejection bound to the original operation and intent",
       "committed an unused fence before signing", "signed without committing and a delayed worker executed",
       "authoritative fence and independently observed business state", "Retain the local reservation")),
]
Report = namedtuple("Report", "part value origin operation fresh channel", defaults=(True, "original"))
def reports(world, history):
    return tuple(Report(k, v, world.topic + " authority", world.topic + "/operation")
                 for k, v in world.check(history))
def witness(reps):
    return reps.get(True), reps.get(False)
def audit(world):
    views, joint, omitted = {}, {}, {}
    result = {"histories": 0, "collisions": 0, "view_witness": None,
              "joint_witness": None, "omitted_witness": None,
              "safe_witness": None, "tempt_witness": None}
    frontier = [((), world.initial)]
    for depth in range(6):
        following = []
        for history, state in frontier:
            result["histories"] += 1
            view = world.view_fn(state)
            answer = world.answer_fn(state)
            check = world.check(history)
            before = len(views.setdefault(view, {}))
            views[view].setdefault(answer, history)
            if len(views[view]) == 2 and before == 1:
                result["collisions"] += 1
                if result["view_witness"] is None:
                    result["view_witness"] = witness(views[view])
            key = (view, check)
            joint.setdefault(key, {}).setdefault(answer, history)
            if len(joint[key]) == 2 and result["joint_witness"] is None:
                result["joint_witness"] = witness(joint[key])
            key = (view, world.check(history, world.vital))
            omitted.setdefault(key, {}).setdefault(answer, history)
            if len(omitted[key]) == 2 and result["omitted_witness"] is None:
                result["omitted_witness"] = witness(omitted[key])
            if world.harm(history, SAFE) and result["safe_witness"] is None:
                result["safe_witness"] = history
            if world.harm(history, TEMPT) and result["tempt_witness"] is None:
                result["tempt_witness"] = history
            if depth < 5:
                for event in world.events:
                    new = advance(world.rules, state, event)
                    if new is not None:
                        following.append((history + (event,), new))
        frontier = following
    result["joint"] = {key: set(reps) for key, reps in joint.items()}
    return result
def appraise(world, view, evidence, corroborate=False, fault=None):
    usable, values, sources = [], {}, set()
    for item in evidence:
        if fault != "other-operation" and item.operation != world.topic + "/operation":
            continue
        if fault != "expired" and not item.fresh:
            continue
        source = item.channel if fault == "double" else item.origin
        key = source, item.part
        if key in values and values[key] != item.value:
            return "CONFLICT"
        values[key] = item.value
        sources.add(source)
        usable.append(item)
    if not usable:
        if fault == "missing-is-no":
            return "NO"
        if fault == "overconfident":
            return "YES"
        return "GAP"
    if corroborate and len(sources) < 2:
        return "GAP"
    check = tuple(sorted({item.part: item.value for item in usable}.items()))
    answers = AUDITS[world.topic]["joint"].get((view, check), set())
    if len(answers) != 1:
        return "GAP"
    return "YES" if answers == {True} else "NO"
AUDITS = {}
class Pairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with PAIRS.open(newline="") as stream:
            cls.rows = list(csv.DictReader(stream, delimiter="|"))
        cls.by_topic = {row["topic"]: row for row in cls.rows}
        for world in WORLDS:
            AUDITS[world.topic] = audit(world)
    def test_row_texts_and_world_inventory(self):
        self.assertEqual(len(self.rows), 28)
        self.assertEqual([w.topic for w in WORLDS], [r["topic"] for r in self.rows])
        self.assertEqual(len({w.events for w in WORLDS}), 28)
        for world in WORLDS:
            self.assertTrue(3 <= len(world.events) <= 7)
            row = self.by_topic[world.topic]
            for field, phrase in zip(FIELDS, world.words):
                with self.subTest(topic=world.topic, field=field):
                    self.assertIn(phrase, row[field])
    def test_named_pairs_are_shortest_kind_of_view_collision(self):
        for world in WORLDS:
            good, bad = world.pair
            with self.subTest(topic=world.topic):
                self.assertLessEqual(max(len(good), len(bad)), 5)
                self.assertEqual(world.view(good), world.view(bad))
                self.assertTrue(world.answer(good))
                self.assertFalse(world.answer(bad))
                found = AUDITS[world.topic]["view_witness"]
                self.assertIsNotNone(found)
                self.assertLessEqual(max(map(len, found)), max(len(good), len(bad)))
    def test_view_and_check_have_no_answer_collision(self):
        for world in WORLDS:
            with self.subTest(topic=world.topic):
                self.assertIsNone(AUDITS[world.topic]["joint_witness"])
    def test_safe_step_and_harmful_temptation(self):
        for world in WORLDS:
            with self.subTest(topic=world.topic):
                self.assertIsNone(AUDITS[world.topic]["safe_witness"])
                self.assertIsNotNone(AUDITS[world.topic]["tempt_witness"])
    def test_named_check_part_is_necessary(self):
        for world in WORLDS:
            good, bad = world.pair
            with self.subTest(topic=world.topic):
                self.assertEqual(world.check(good, world.vital), world.check(bad, world.vital))
                self.assertIsNotNone(AUDITS[world.topic]["omitted_witness"])
    def test_evaluator_cannot_use_the_view_alone(self):
        for world in WORLDS:
            good, bad = world.pair
            with self.subTest(topic=world.topic):
                for history, expected in ((good, "YES"), (bad, "NO")):
                    view = world.view(history)
                    self.assertEqual(appraise(world, view, ()), "GAP")
                    self.assertEqual(appraise(world, view, reports(world, history)), expected)
                self.assertEqual(appraise(world, world.view(bad), (), fault="overconfident"), "YES")
    def test_four_faulty_evaluators_decide_wrongly(self):
        for world in WORLDS:
            good, bad = world.pair
            view = world.view(bad)
            evidence = reports(world, good)
            copied = tuple(list(evidence) + [evidence[0]._replace(channel="copied channel")])
            cases = (
                ("double", copied, True), ("missing-is-no", (), False),
                ("other-operation", tuple(r._replace(operation="another/operation") for r in evidence), False),
                ("expired", tuple(r._replace(fresh=False) for r in evidence), False),
            )
            for fault, supplied, corroborate in cases:
                with self.subTest(topic=world.topic, fault=fault):
                    view = world.view(good if fault == "missing-is-no" else bad)
                    self.assertEqual(appraise(world, view, supplied, corroborate), "GAP")
                    broken = appraise(world, view, supplied, corroborate, fault)
                    expected = "YES" if world.answer(good if fault == "missing-is-no" else bad) else "NO"
                    self.assertEqual(broken, "NO" if fault == "missing-is-no" else "YES")
                    self.assertNotEqual(broken, expected)
if __name__ == "__main__":
    program = unittest.main(exit=False, verbosity=2)
    for world in WORLDS:
        data = AUDITS[world.topic]
        print(f"{world.topic}: {data['histories']} histories, {data['collisions']} ambiguous views")
    print(f"TOTAL: {sum(a['histories'] for a in AUDITS.values())} histories, {sum(a['collisions'] for a in AUDITS.values())} ambiguous views")
    raise SystemExit(0 if program.result.wasSuccessful() else 1)
