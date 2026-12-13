import json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
from genlayer_py import create_client,create_account
from genlayer_py.chains import studionet

v,d = "2.32.3","2024-05-29"
h = "55365417734eb18255590a9ff9eb97e9e1da868d4ccd6402399eaf68af20a760"
cases = {"ReleaseProof":([v,d],"ON_TIME"),"OpenSourceProof":([v,"Apache-2.0"],"DECLARATION_MATCH"),
         "RoadmapProof":([["2.32.2",d],[v,d]],"ALL_ON_TIME"),"GrantProof":([v,d,h],"DELIVERED"),
         "DisputeResolver":([v,h],"CORROBORATED")}

def fees(estimate):
    return {k:estimate[k] for k in ("distribution","feeValue","messageAllocations") if k in estimate}

def run(name):
    source = Path("contracts/"+name+".py").read_bytes()
    p = Path("evidence/"+name+".json")
    sha = hashlib.sha256(source).hexdigest()
    data = json.loads(p.read_text()) if p.exists() else {}
    if data.get("sha256")!=sha:
        data = {"sha256":sha}
    def save():
        p.write_text(json.dumps(data,indent=2)+"\n")
    account = create_account()
    c = create_client(chain=studionet,account=account)
    def confirm(stage):
        entry = data[stage]
        r = c.wait_for_transaction_receipt(entry["hash"],interval=3500,retries=110,wait_until="finalized")
        entry.update(lifecycle=r["lifecycle"],execution=r["txExecutionResultName"])
        save()
        if entry["lifecycle"]["state"]!="finalized" or entry["lifecycle"]["outcome"]!="accepted" or entry["execution"]!="FINISHED_WITH_RETURN":
            raise RuntimeError(entry)
        return r
    if "deploy" not in data:
        data["deploy"]={"hash":c.deploy_contract(code=source,args=[],fees=fees(c.estimate_transaction_fees()))}
        save()
    if not data.get("address"):
        data["address"]=confirm("deploy")["data"]["contract_address"]
        save()
    print(name,data["address"])
    terms,expected=cases[name]
    if "write" not in data:
        nonce=uuid4().hex
        call=dict(address=data["address"],function_name="verify",args=[nonce,"requests",json.dumps(terms)])
        tx=c.write_contract(**call,fees=fees(c.estimate_transaction_fees_for_write(**call)))
        data["write"]={"hash":tx,"key":account.address.lower()+"-"+nonce}
        save()
    confirm("write")
    result=c.read_contract(address=data["address"],function_name="get_case",args=[data["write"]["key"]])
    data.update(result=result,expected=expected,passed=result.get("verdict")==expected)
    save()
    print(name,result.get("verdict"))
    if not data["passed"]:
        raise RuntimeError("Unexpected verdict")

if __name__=="__main__":
    with ThreadPoolExecutor(5) as pool:
        jobs={name:pool.submit(run,name) for name in cases}
        errors=[]
        for name,job in jobs.items():
            try:
                job.result()
            except Exception as exc:
                errors.append(name)
                print(name,str(exc)[:450])
        if errors:
            raise SystemExit(str(errors))
