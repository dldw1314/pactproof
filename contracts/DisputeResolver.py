# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
import json
import re
from datetime import date
import genlayer as gl
from genlayer.storage import TreeMap

def require(condition):
    if not condition:
        raise gl.vm.UserError("Invalid commitment")

def day(value):
    require(isinstance(value,str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",value))
    try:
        date.fromisoformat(value)
    except ValueError:
        require(False)
    return value

def version(v):
    require(isinstance(v,str) and re.fullmatch(r"[0-9][0-9a-z.]{0,39}",v))
    return v

def digest(h):
    return isinstance(h,str) and bool(re.fullmatch("[a-f0-9]{64}",h))

def fetch(url):
    r = gl.nondet.web.get(url)
    if r.status != 200 or not r.body:
        raise ValueError("No evidence")
    return json.loads(r.body.decode("utf-8"))

def release(package,v):
    root = "https://pypi.org/pypi/"+package+"/"+v+"/json"
    data = fetch(root)
    info = data["info"]
    if re.sub("[-_.]+","-",info["name"].lower()) != package or info["version"] != v:
        raise ValueError("Identity mismatch")
    files = []
    for item in data["urls"]:
        h = item["digests"]["sha256"]
        if not digest(h) or type(item["yanked"]) != bool:
            raise ValueError("Malformed artifact")
        files.append([item["filename"],item["packagetype"],day(item["upload_time_iso_8601"][:10]),h,item["yanked"]])
    if not files or len(files)>200:
        raise ValueError("Missing or oversized release")
    return {"url":root,"license":str(info.get("license_expression") or info.get("license") or "")[:120],"files":sorted(files)}

def available(r):
    return [f for f in r["files"] if not f[4]]

def validate(t):
    require(len(t)==2 and digest(t[1]))
    version(t[0])

def check(package,t):
    r = release(package,t[0])
    url = "https://pypi.org/pypi/"+package+"/json"
    other = fetch(url)
    if re.sub("[-_.]+","-",other["info"]["name"].lower())!=package:
        raise ValueError("Wrong project")
    left = sorted([[f[0],f[3],f[4]] for f in r["files"]])
    right = sorted([[f["filename"],f["digests"]["sha256"],f["yanked"]] for f in other["releases"][t[0]]])
    if not right or any(not digest(f[1]) or type(f[2])!=bool for f in right):
        raise ValueError("Incomplete data")
    active = [f[1] for f in left if not f[2]]
    verdict = "CONFLICT" if left!=right else "CORROBORATED" if t[1] in active else "NOT_ACTIVE"
    return {"verdict":verdict,"sources":[r["url"],url],"differences":sorted([f for f in left if f not in right]+[f for f in right if f not in left])[:4]}


def evaluate(package,terms):
    try:
        result = check(package,terms)
    except Exception:
        result = {"verdict":"INSUFFICIENT_EVIDENCE"}
    return json.dumps(result,sort_keys=True)

class DisputeResolver(gl.contract.Contract):
    records: TreeMap[str,str]

    def __init__(self):
        pass

    @gl.public.view
    def get_case(self, key: str) -> dict:
        return json.loads(self.records[key]) if key in self.records else {}

    @gl.public.write
    def verify(self, nonce: str, package: str, terms_json: str) -> dict:
        require(re.fullmatch("[a-z0-9]{1,32}",nonce))
        require(len(package)<=80 and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*",package))
        require(len(terms_json)<=1024)
        terms = json.loads(terms_json)
        require(isinstance(terms,list))
        validate(terms)
        key = str(gl.message.sender_address).lower()+"-"+nonce
        if key in self.records:
            raise gl.vm.UserError("Duplicate case")
        evidence = gl.eq_principle.strict_eq(lambda: evaluate(package,terms))
        result = {"package":package,"terms":terms,**json.loads(evidence)}
        self.records[key] = json.dumps(result)
        return result
