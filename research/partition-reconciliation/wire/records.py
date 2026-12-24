"""Build a closed structural JSON Schema and examples for six proposed sidecars.
Demonstration references are local fixture IDs. This does not check signatures.
"""
from pathlib import Path
import json

base = Path(__file__).parent
common = dict(profile="WWAP-RECONCILE/0.1-draft", domain="X", owner="unit-owner",
              epoch=8, sequence=44, predecessor="event-43", operation="sale-7",
              purpose="case-review", retention="ttl-policy-A", evidence="evidence-root",
              policy="recognition-3", issuer_proof="fixture-only", executable=False)
examples = {
    "DecisionCut": dict(document="procedure-1", heads=["head-A","head-C"],
                        write_frontier={"actor-A":["base"]}, renderer="am-js-3.6.0",
                        materialized="read-set-root", dependencies="support-root",
                        terms="term-7", grant_chain="G1", mandate="M3",
                        owner_positions=["grant-owner:11","writer:44"], gaps=[],
                        time_bounds=[321,324], notice="delivery-record-3"),
    "RepairNotice": dict(target="science:r1", replacement="science:r2",
                         kind="WITHDRAWAL", valid_from=240, observed=310, recorded=330,
                         issuer_scope="lab-X:science", prior_status="status:11",
                         index_cut="reverse-index:44", barrier="lab-X:12"),
    "Impact": dict(notice="N1", cut="DC1", use="u7", obligation="o7",
                   unit="item-1", old_bom="bom:1", proposed_bom="bom:2",
                   original_policy="allocator:order-1", asset="USD:book-X", exponent=6,
                   pool="15000", old_vector="retained-v1", new_vector="retained-v2",
                   comparison_scope="terms:correction-clause", state="REVIEW"),
    "Finding": dict(cause="N1", issue="contributor-identity", evidence_view="sealed-view-3",
                    panel_policy="DSP:case3", finding="author-D",
                    eligibility="affected-revisions:root1", exceptions="case-index-5",
                    appeal="reviewable", recognition="LOCAL_ONLY", supersedes="none"),
    "MemberDisposition": dict(finding="F1", utilization="u7", obligation="o7",
                              slice="C-free", version=2, beneficiary="D", action="REASSIGN",
                              amount="300", asset="USD:book-X", exponent=6, terms="term-7",
                              member="m1", notice="ack:1", due_process="appeal-closed",
                              recognized_by="source-X", recovery_group="loss-7",
                              mandate_ref="decision-ref", expiry=900),
    "ObligationView": dict(utilization="u7", obligation="o7", unit="item-1",
                           slice="C-root", version=2, terms="term-7", asset="USD:book-X",
                           exponent=6, face="630", paid="210", reserved="120", free="300",
                           suspense="0", retired_by_lawful_disposition="0",
                           beneficiary_view="P1", allocation="allocation:v2", case="F1",
                           owner_cut="X:44", funding="reservation-root", route="packet:2",
                           recognition="LOCAL_ONLY", expiry=900, status="PARTIAL",
                           transferable=False)
}
def string():
    return {"type":"string","minLength":1,"maxLength":256}

def field(k,v):
    if k in ("profile","record","executable","transferable"):
        return {"const":v}
    if k in ("pool","face","paid","reserved","free","amount","suspense","retired_by_lawful_disposition"):
        return {"type":"string","pattern":"^(0|[1-9][0-9]{0,37})$"}
    if type(v) is int:
        return {"type":"integer","minimum":0,"maximum":18 if k=="exponent" else 2**53-1}
    if k=="write_frontier":
        return {"type":"object","maxProperties":128,"propertyNames":string(),
                "additionalProperties":field("heads",[])}
    if k=="time_bounds":
        return {"type":"array","minItems":2,"maxItems":2,"items":field("time",0)}
    if type(v) is list:
        return {"type":"array","maxItems":128,"minItems":0 if k=="gaps" else 1,
                "uniqueItems":True,"items":string()}
    choices = {"kind":["WITHDRAWAL","ORIGIN_CHANGE","GRANT_EVENT","CONTRADICTION"],
               "state":["REVIEW","EXCLUDED","UNRESOLVED"],"action":["REASSIGN","DENY","COMPENSATE","REFUND"],
               "recognition":["LOCAL_ONLY","RECOGNIZED","REFUSED","UNKNOWN"],
               "status":["PARTIAL","DISPUTED","PAYABLE","SETTLED","IN_DOUBT","SUSPENSE"]}
    return {"enum":choices[k]} if k in choices else string()

PARTS = ("paid","reserved","free","suspense","retired_by_lawful_disposition")
STRUCTURAL = ("Structure only. A record that passes this schema is not accepted by a receiver and "
              "authorizes nothing. The receiver separately verifies the issuer, the scope and the "
              "current state at the owner.")
SUMS = ("A receiver also checks what this schema cannot express: paid + reserved + free + suspense + "
        "retired_by_lawful_disposition equals face, and status SETTLED only when reserved, free and "
        "suspense are 0.")

def consistent(r):
    """The amounts of one ObligationView fit together. Still no proof that they are true."""
    return (int(r["face"])==sum(int(r[k]) for k in PARTS)
            and (r["status"]!="SETTLED" or all(r[k]=="0" for k in ("reserved","free","suspense"))))

def data():
    records = {k:{**common,"record":k,**v} for k,v in examples.items()}
    for kind, issuer, position in (
        ("DecisionCut","consumer",1),("RepairNotice","lab-X",12),
        ("Impact","reviewer",3),("Finding","panel",7),
        ("MemberDisposition","forum-X",11),("ObligationView","source-X",44)):
        records[kind].update(owner=issuer, sequence=position,
                             predecessor=f"{issuer}:{position-1}")
    schema = {"$schema":"https://json-schema.org/draft/2020-12/schema",
              "title":"WWAP-RECONCILE/0.1-draft • non-executable sidecars",
              "description":STRUCTURAL,
              "oneOf":[{"type":"object","properties":{k:field(k,v) for k,v in r.items()},
                        "additionalProperties":False,"required":list(r)} for r in records.values()]}
    for shape in schema["oneOf"]:
        if shape["properties"]["record"]["const"]=="ObligationView":
            shape["description"]=SUMS
    return records,schema

def body(obj):
    return json.dumps(obj,indent=2,ensure_ascii=False)+"\n"

def verify(records,schema):
    import jsonschema
    jsonschema.Draft202012Validator.check_schema(schema)
    validate=jsonschema.Draft202012Validator(schema).is_valid
    for record in records.values():
        assert validate(record)
        assert not validate(dict(record,executable=True))
        assert not validate(dict(record,authority_to_post=True))
        assert not validate({k:v for k,v in record.items() if k!="operation"})
    view=records["ObligationView"]
    assert not validate(dict(view,transferable=True))
    assert not validate(dict(view,paid="-10"))
    assert not validate(dict(view,face=630))
    assert consistent(view)
    # Both have a valid shape. Only the receiver's own check of the amounts refuses them.
    for changed in (dict(view,paid="330"),dict(view,status="SETTLED")):
        assert validate(changed) and not consistent(changed)
    assert consistent(dict(view,status="SETTLED",paid="630",reserved="0",free="0"))
    print("6 examples, 21 structural refusals, 2 separate counterexamples with a valid shape")

if __name__ == "__main__":
    import sys
    records,schema=data()
    for name,obj in [("examples.json",records),("records.schema.json",schema)]:
        if "--write" in sys.argv:
            (base/name).write_text(body(obj))
        assert body(obj)==(base/name).read_text()
    if "--validate" in sys.argv:
        verify(records,schema)
