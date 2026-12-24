"""How the vectors of core.md are checked. GROUPS names the profiles that need each file, and STEPS explains the step words. A profile that includes another one needs the files of both."""
import wwap_core as core
from slh_dsa import PARAMS, SLHDSA


def encoding(case, _):
    return {"canonical": core.canonical(core.parse(bytes.fromhex(case["bytes"]))).hex()}


def digests(case, _):
    if "record" in case:
        return {"signed_bytes": core.signed_bytes(case["record"]).hex(), "digest": core.digest(case["record"])}
    if "bytes" in case:
        return {"digest": core.raw_digest(bytes.fromhex(case["bytes"]))}
    return {"key_id": core.key_id(case["suite"], core.unb64(case["public_key"]))}


def signatures(case, _):
    if case["suite"] not in PARAMS:
        return None  # an optional suite that this reference does not contain
    return {"valid": SLHDSA(case["suite"]).verify(bytes.fromhex(case["message"]), core.unb64(case["signature"]), core.unb64(case["public_key"]))}


def forms(case, _):
    raw = core.canonical(case["record"])
    if "fill" in case:  # a long record, without printing it: repeat the text until the record has this size
        text, size = case["fill"]["replace"], case["fill"]["size"]
        raw = raw.replace(text.encode(), text.encode() * (size - len(raw) + len(text)))
    core.check_record(core.parse(raw), case["expected_type"])
    return {"accepted": True}


def identities(case, records):
    state = core.identity_state([records[n] for n in case["identity_records"]], [records[n] for n in case.get("confirmed", ())])
    return {"identity": state["identity"], "sequence": state["sequence"], "key_ids": sorted(state["keys"]), "threshold": state["threshold"]}


def signers(case, records):
    sent = {name: [records[n] for n in names] for name, names in case["evidence"].items()}
    held = {name: [records[n] for n in names] for name, names in case.get("held", {}).items()}
    record = core.check_record(records[case["record"]], case["expected_type"])
    state = core.signer_state(record, sent["identity_records"], held.get("identity_records", ()))
    mine = lambda name: [r for r in sent[name] + held.get(name, []) if r["identity"] == state["identity"]]
    core.check_signer(record, state, case["at"], mine("delegations"), mine("revocations"))
    return {"accepted": True}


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
    core.check_reply(records[case["quote"]], records[case["acceptance"]], record, bytes.fromhex(case["content"]) if "content" in case else None)
    return {"accepted": True}


def lists(case, records):
    reply = core.check_record(records[case["list"]], "wwap.open-operations-list")
    return core.check_list(records[case["question"]], reply, [records[n] for n in case["revocations"]], case["identity_sequence"])


def _given(step, records):
    """The parameters of a step, with the records in place of their names."""
    given = {k: records.get(v) if k in ("record", "acceptance", "delegation", "order", "answer", "lookup") else v for k, v in step.items() if k not in ("do", "expect")}
    return {**given, "evidence": [records[n] for n in step["evidence"]]} if "evidence" in step else given


def operations(case, records):
    provider, out = core.Provider([records[n] for n in case["quotes"]], int(case["balance"]), case.get("other", ())), []
    for step in case["steps"]:
        given, do = _given(step, records), step["do"]
        if do == "finish":
            given["operation_key"] = records[given.pop("of", "acceptance")]["operation_key"]
        if do == "restore":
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
    keeper = core.RecordKeeper([records[n] for n in case["quotes"]], case["record_keeper"], int(case["balance"]) if "balance" in case else None, case.get("other", ()))
    out = []
    for step in case["steps"]:
        given, do = _given(step, records), step["do"]
        acceptance = given.pop("acceptance") if do == "lookup" else given.get("acceptance")
        try:
            result = getattr(keeper, do)(**given)
            out.append(result or (keeper.view(acceptance) if acceptance else {"operations": len(keeper.operations)}))
        except core.Refused as error:
            out.append({"error": error.code})
    return out


def set_aside(case, records):
    return core.set_aside(records[case["quote"]], records[case["acceptance"]], [records[n] for n in case["evidence"]])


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
    "manifests": (manifests, ["wwap:caller/1"]),
    "requests": (requests, ["wwap:provider/1"]),
    "quotes": (quotes, ["wwap:caller/1"]),
    "replies": (replies, ["wwap:caller/1"]),
    "lists": (lists, ["wwap:caller/1"]),
    "operations": (operations, ["wwap:provider/1"]),
    "record-keepers": (record_keepers, ["wwap:record-keeper/1"]),
    "set-aside": (set_aside, ["wwap:caller/1"]),
    "conversions": (conversions, ["a bridge under WIR-042"]),
    "bodies": (bodies, ["wwap:caller/1", "wwap:provider/1"]),
    "frames": (frames, ["binding frame-stream", "binding frame-websocket"]),
}
STEPS = {
    "accept": "An acceptance arrives at the provider",
    "lookup": "A signed question for the state arrives",
    "close": "A close arrives",
    "open_operations": "A question for open operations arrives. evidence names the new revocations and identity records that come with it. room is the largest number of rows in both lists of the reply together",
    "finish": "The provider itself changes the state. When no answer is named, it has no extension",
    "reserve": "The quote and the acceptance arrive at the record keeper, and for an order the order. delegation is null or missing for a signature with an identity key",
    "charge": "The signed answer of the provider arrives at the record keeper. When no answer is named, it has no extension",
    "pause": "The party that decides could not be reached. begins and at are two of its notes in a row that a message from outside arrived",
    "restore": "The provider restarts from a backup that holds only the operations of the records in keep",
    "rebuild": "The provider has found the missing decisions again",
    "announce": "The provider publishes this manifest, which says since when its records are incomplete",
    "give_back": "A party sends back the last operation record that it has, with the quote, the acceptance and its own lookup",
    "sign_again": "A quote comes back to its issuer after a change of keys. The result is the digest of the record that it signs again",
}
