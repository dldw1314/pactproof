"""Offline policy tests. No network, validator or wallet needed."""
import json
import unittest
from types import SimpleNamespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
H = "b"*64
V = "1.0"
D = "2025-01-01"

class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.file = dict(filename="demo.tar.gz",packagetype="sdist",digests={"sha256":H},
                         yanked=False,upload_time_iso_8601=D+"T12:00:00Z")
        self.info = dict(name="demo",version=V,license="MIT")
        self.other = self.file.copy()
    def fetch(self,url):
        if url.endswith("/demo/json"):
            return dict(info=self.info,releases={V:[self.other]})
        return dict(info=self.info,urls=[self.file])
    def policy(self,name):
        src=(ROOT/"contracts"/(name+".py")).read_text().split("class "+name)[0]
        env={"gl":SimpleNamespace(vm=SimpleNamespace(UserError=ValueError))}
        exec(src.replace("import genlayer as gl","").replace("from genlayer.storage import TreeMap",""),env)
        env["fetch"]=self.fetch
        return env
    def verdict(self,name,terms):
        env=self.policy(name)
        env["validate"](terms)
        return json.loads(env["evaluate"]("demo",terms))["verdict"]
    def test_inclusive_deadline(self):
        self.assertEqual(self.verdict("ReleaseProof",[V,D]),"ON_TIME")
    def test_overdue(self):
        self.assertEqual(self.verdict("ReleaseProof",[V,"2024-12-31"]),"LATE")
    def test_wrong_identity(self):
        self.info["name"]="other"
        self.assertEqual(self.verdict("ReleaseProof",[V,D]),"INSUFFICIENT_EVIDENCE")
    def test_missing_license(self):
        self.info["license"]=None
        self.assertEqual(self.verdict("OpenSourceProof",[V,"MIT"]),"REVIEW_REQUIRED")
    def test_wheel_only(self):
        self.file["packagetype"]="bdist_wheel"
        self.assertEqual(self.verdict("OpenSourceProof",[V,"MIT"]),"NO_ACTIVE_SDIST")
    def test_yanked(self):
        self.file["yanked"]=True
        self.assertEqual(self.verdict("GrantProof",[V,D,H]),"YANKED")
    def test_wrong_hash(self):
        self.assertEqual(self.verdict("GrantProof",[V,D,"c"*64]),"HASH_NOT_LISTED")
    def test_invalid_digest(self):
        with self.assertRaises(ValueError):
            self.verdict("GrantProof",[V,D,"short"])
    def test_dispute(self):
        self.other["yanked"]=True
        self.assertEqual(self.verdict("DisputeResolver",[V,H]),"CONFLICT")
    def test_matching_sources(self):
        self.assertEqual(self.verdict("DisputeResolver",[V,H]),"CORROBORATED")
    def test_partial_roadmap(self):
        self.assertEqual(self.verdict("RoadmapProof",[[V,D],["2.0",D]]),"INCOMPLETE_EVIDENCE")
    def test_duplicate_milestones(self):
        with self.assertRaises(ValueError):
            self.verdict("RoadmapProof",[[V,D],[V,D]])
    def test_bad_date(self):
        with self.assertRaises(ValueError):
            self.verdict("ReleaseProof",[V,"2025-02-29"])
