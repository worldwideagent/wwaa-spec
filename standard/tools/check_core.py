"""How the vectors of core.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
from slh_dsa import PARAMS, SLHDSA


def encoding(case, _):
    return {"canonical": core.canonical(core.parse(bytes.fromhex(case["bytes"]))).hex()}


def digests(case, _):
    if "algorithm" in case:
        return {"digest": core.digest(case["record"], case["algorithm"])}
    if "record" in case:
        return {"signed_bytes": core.signed_bytes(case["record"]).hex(), "digest": core.digest(case["record"])}
    if "bytes" in case:
        return {"digest": core.raw_digest(bytes.fromhex(case["bytes"]))}
    return {"key_id": core.key_id(case["suite"], core.unb64(case["public_key"]))}


def signatures(case, _):
    if case["suite"] not in PARAMS:
        return None  # an optional suite that this reference does not contain
    return {"valid": SLHDSA(case["suite"]).verify(bytes.fromhex(case["message"]), core.unb64(case["signature"]), core.unb64(case["public_key"]))}


def forms(case, _, known=core.EXTENSIONS):
    raw = core.canonical(case["record"])
    if "fill" in case:  # a long record, without printing it: repeat the text until the record has this size
        text, size = case["fill"]["replace"], case["fill"]["size"]
        raw = raw.replace(text.encode(), text.encode() * (size - len(raw) + len(text)))
    core.check_record(core.parse(raw), case["expected_type"], known, definitions=case.get("implements"))
    return {"accepted": True}


def identities(case, records):
    state = core.identity_state([records[n] for n in case["identity_records"]], [records[n] for n in case.get("confirmed", ())],
                                case.get("retired", ()), [records[n] for n in case.get("recorded", ())])
    return {"identity": state["identity"], "sequence": state["sequence"], "key_ids": sorted(state["keys"]), "threshold": state["threshold"]}


def signers(case, records):
    sent = {name: [records[n] for n in names] for name, names in case["evidence"].items()}
    held = {name: [records[n] for n in names] for name, names in case.get("held", {}).items()}
    record, known, ended = core.check_record(records[case["record"]], case["expected_type"]), held.get("identity_records", ()), None
    for name in case.get("seen", ()):  # one later identity record after the other, each in an earlier message
        known, code = core.learn(known, records[name])
        ended = code and (int(records[name]["sequence"]), code)
    noted = case.get("noted") and {**case["noted"], "digest": core.digest(records[case["noted"]["record"]])}
    state = core.signer_state(record, sent["identity_records"], known, noted)
    if ended and int(state["sequence"]) < ended[0]:
        raise core.Refused(ended[1], "the earlier key state has ended")
    mine = lambda name: [r for r in sent[name] + held.get(name, []) if r["identity"] == state["identity"]]
    core.check_signer(record, state, case["at"], mine("delegations"), mine("revocations"))
    return {"accepted": True}


def memories(case, _):
    memory, out = core.Memory(case["room"]), []
    for step in case["steps"]:
        given = {k: v for k, v in step.items() if k not in ("do", "expect")}
        try:
            out.append(getattr(memory, step["do"])(**given) or memory.view())
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def reaches(case, _):
    return core.reach(case["extension"], case["quote"], case["acceptance"], case["record"])


def agreements(case, _):
    try:
        core.check_replaced(case["extension"], case["quote"], case["acceptance"], case["signed"], case["loses"])
        return {"allowed": True}
    except core.Refused as error:
        return {"allowed": False, "error": error.code}


def manifests(case, records):
    manifest = core.check_record(records[case["manifest"]], "wwap.manifest")
    state = core.check_manifest(manifest, case["at"], records.get(case.get("held")))
    core.check_signer(manifest, state, case["at"], manifest["delegations"], manifest["revocations"])
    return {"identity": state["identity"], "sequence": state["sequence"]}


def requests(case, records):
    core.check_request(records[case["manifest"]], core.check_record(records[case["request"]], "wwap.request"), bytes.fromhex(case["input"]), case["at"], case.get("free", False))
    return {"accepted": True}


def quotes(case, records):
    core.check_quote(records[case["request"]], core.check_record(records[case["quote"]], "wwap.quote"), case["at"], case["assets"])
    return {"accepted": True}


def replies(case, records):
    record = core.check_record(records[case["record"]], case["expected_type"])
    core.check_reply(records[case["quote"]], records[case["acceptance"]], record, bytes.fromhex(case["content"]) if "content" in case else None, records.get(case.get("answer")))
    if "beside" in case:
        beside = [records[n] for n in case["beside"]]
        for item in beside:
            core.check_reply(records[case["quote"]], records[case["acceptance"]], item)
        return {"accepted": True, "counts": core.answer_counts(records[case["quote"]], record, beside)}
    if "first" in case:
        return {"accepted": True, "late_charge": core.late_charge(records[case["quote"]], records[case["first"]], record)}
    return {"accepted": True}


def lists(case, records):
    reply = core.check_record(records[case["list"]], "wwap.open-operations-list")
    return core.check_list(records[case["question"]], reply, [records[n] for n in case["revocations"]], case["identity_sequence"])


def _given(step, records):
    """The parameters of a step, with the records in place of their names."""
    given = {k: records.get(v) if k in ("record", "acceptance", "delegation", "order", "answer", "lookup", "receipt", "newest", "refusal") else v for k, v in step.items() if k not in ("do", "expect")}
    for field in ("evidence", "stored"):
        if field in step:
            given[field] = [records[n] for n in step[field]]
    return given


def operations(case, records):
    provider, out = core.Provider([records[n] for n in case["quotes"]], int(case["balance"]), case.get("other", ()), case.get("payments", ())), []
    for step in case["steps"]:
        given, do = _given(step, records), step["do"]
        if do in ("store", "finish", "refund", "charge_refused"):
            given["operation_key"] = records[given.pop("of", "acceptance")]["operation_key"]
        if "keep" in given:
            given["keep"] = [records[n]["operation_key"] for n in given["keep"]]
        try:
            result = getattr(provider, do)(**given)
            if result is None:
                result = {"operations": len(provider.operations)}
            out.append({"digest" if do == "sign_again" else "state": result} if isinstance(result, str) else result)
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def record_keepers(case, records):
    copies = {"first": core.RecordKeeper([records[n] for n in case["quotes"]], case["record_keeper"], int(case["balance"]) if "balance" in case else None, case.get("other", ()))}
    out = []
    for step in case["steps"]:
        given, do = _given(step, records), step["do"]
        keeper = copies[given.pop("copy", "first")]
        if do == "copy":
            copies[step["as"]] = keeper.copy()
            out.append({"copies": len(copies)})
            continue
        acceptance = given.pop("acceptance") if do == "lookup" else given.get("acceptance")
        try:
            result = getattr(keeper, do)(**given)
            out.append({"digest": result} if isinstance(result, str) else result or (keeper.view(acceptance) if acceptance else {"operations": len(keeper.operations)}))
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def set_aside(case, records):
    return core.set_aside(records[case["quote"]], records[case["acceptance"]], [records[n] for n in case["evidence"]])


def balances(case, _):
    balance, out = core.Balance(case["free"]), []
    for step in case["steps"]:
        given = {name: value for name, value in step.items() if name not in ("do", "expect")}
        balance.tick(step["at"])
        try:
            getattr(balance, step["do"])(**given)
            out.append(balance.view())
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def conversions(case, _):
    return core.convert(case["amount"], case["exponent"], case["target_exponent"])


def bodies(case, _):
    return core.check_body(case["operation"], case["body"], case["reply"])


def frames(case, _):
    return core.unframe(bytes.fromhex(case["bytes"]))


GROUPS = {
    "encoding": (encoding, ["wwap:verify/1"]),
    "digests": (digests, ["wwap:verify/1"]),
    "signatures": (signatures, ["wwap:verify/1"]),
    "forms": (forms, ["wwap:verify/1"]),
    "identities": (identities, ["wwap:verify/1"]),
    "signers": (signers, ["wwap:verify/1"]),
    "memories": (memories, ["wwap:verify/1"]),
    "reaches": (reaches, ["wwap:caller/1", "wwap:provider/1"]),
    "agreements": (agreements, ["wwap:caller/1", "wwap:provider/1"]),
    "manifests": (manifests, ["wwap:caller/1"]),
    "requests": (requests, ["wwap:provider/1"]),
    "quotes": (quotes, ["wwap:caller/1"]),
    "replies": (replies, ["wwap:caller/1"]),
    "lists": (lists, ["wwap:caller/1"]),
    "operations": (operations, ["wwap:provider/1"]),
    "record-keepers": (record_keepers, ["wwap:record-keeper/1"]),
    "set-aside": (set_aside, ["wwap:caller/1"]),
    "balances": (balances, ["wwap:provider/1", "wwap:record-keeper/1"]),
    "conversions": (conversions, ["a bridge under WIR-042"]),
    "bodies": (bodies, ["wwap:caller/1", "wwap:provider/1"]),
    "frames": (frames, ["binding frame-stream", "binding frame-websocket"]),
}
UNTESTED = {  # requirements without a case, each with the reason. check.py prints them
    "WIR-044": "It is about the connection, the carrier and the host. A record or a body does not show them.",
    "WIR-049": "It says what a claim names. The claim is made about these files and is not in them.",
    "WIR-056": "The two ends agree on the names of their tools, and the carrier has its own frame. The bodies inside are those of core/bodies.",
}
STEPS = {
    "accept": "An acceptance arrives at the provider",
    "lookup": "A signed question for the state arrives",
    "close": "A close arrives",
    "open_operations": "A question for open operations arrives. evidence names the new revocations and identity records that come with it. room is the largest number of rows in both lists of the reply together",
    "finish": "The provider itself changes the state. Use the answer named here or stored earlier. If neither step names one, the answer has no extension. receipt is what the provider signs when it keeps the payment record itself. newest is the latest receipt it holds from another record keeper. Check a charge against the stored answer before reporting ready",
    "refund": "The provider wants the caller to have amount back in total. returns is what goes back now. receipt is the revision that the provider signs for it, when it keeps the payment record itself. newest is the newest receipt of another record keeper, and is left out when that party did not answer",
    "charge_refused": "Another record keeper has refused the charge with NOT_AUTHORIZED. newest is its newest receipt, and refusal its signed operation in state refused. Each is left out when the provider does not hold it",
    "show_receipt": "A signed question for the state arrives. The result is the digest of the receipt in the reply",
    "store": "The provider stores its signed answer. It has not charged or sent anything yet. When this step names an answer the provider checks it now and keeps it through a wait in state unknown",
    "reserve": "The quote and the acceptance arrive at the record keeper, and for an order the order. delegation is null or missing for a signature with an identity key",
    "charge": "The signed answer of the provider arrives at the record keeper. When no answer is named, it has no extension",
    "pause": "The party that decides could not be reached. begins and at are two of its notes in a row. Nothing was decided between them because of a date. acceptance names the only operation for which the pause has ended, because its parties brought its records back",
    "back_up": "The provider makes a backup of its books",
    "restore": "The provider restarts from its last backup. With keep, the backup holds only the operations of the records in keep, each in its last state",
    "copy": "Somebody copies the storage of the record keeper, and the copy named in as runs too. Both write their notes to the same place. In the other steps copy says which of them decides, and first is the one that was there at the beginning",
    "start": "The record keeper starts again and compares the note with its last change",
    "lose_note": "The place that holds the note is empty",
    "crash": "The record keeper had stopped between its last change and the note of it, so the place still holds the note before. The reply that the step before shows never left",
    "rebuild": "The provider has found the missing decisions again",
    "announce": "The provider publishes this manifest, which says since when its records are incomplete",
    "give_back": "A party sends back the last operation record that it has, with the quote, the acceptance, its own lookup and the receipt when one is named",
    "sign_again": "A quote, or a stored operation, answer or receipt, comes back to its issuer after a change of keys. For an operation, answer or receipt, compare with the records named in stored at the time of issue. Return the original digest on a match and BINDING_MISMATCH otherwise",
    "receive": "Records of one identity arrive and are verified. asked_at is the instant when the verifier put the question that they answer, and is left out when it asked for nothing. issued_at is the instant inside the newest of them. keeps lists the delegations that a newer identity record keeps",
    "lose": "The verifier restores a backup that can lack its newest records",
    "tidy": "The verifier forgets everything that it may forget",
    "use": "Somebody wants to spend with this delegation. recent_seconds is the age of information that the policy of the verifier accepts",
    "paid_in": "Money comes from outside. waits is false when the party lets the owner use it at once",
    "let_use": "The party lets the owner use money that can still be taken back",
    "spend": "The owner spends this amount: it pays, or an acceptance sets it aside",
    "taken_back": "The party signs that the bank has taken back a payment or a part of it. for names the payment and name is that of the return. A new record is issued at this step. A copy keeps the original digest and issued_at",
    "collect": "The party takes what the owner owes it from the free money",
    "tick": "Nothing arrives. The time is at",
}
