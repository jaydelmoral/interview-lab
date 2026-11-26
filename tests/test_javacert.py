"""Spec 0003: the Java certification-style module (17 / 21 / 25) and its free starter questions."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from interview_lab.domain import exam as ex
from tests.helpers import ROOT, RunningServer

FILE = ROOT / "bank" / "questions" / "java-cert.json"
QUESTIONS = json.loads(FILE.read_text(encoding="utf-8"))


def cand(ref_id, min_java):
    return {"ref": {"t": "mcq", "id": ref_id}, "module": "java-cert", "level": "mid", "min_java": min_java, "language": "java", "tags": [], "minutes": 1.5}


class FreeQuestionsTest(unittest.TestCase):
    def test_shape_and_versions(self):
        self.assertEqual(12, len(QUESTIONS))
        for q in QUESTIONS:
            self.assertEqual("java-cert", q["module"])
            self.assertIn(q["min_java"], (17, 21))                       # nothing unverified ships in the free bank
            self.assertTrue(q["code"].strip(), q["id"])
            self.assertEqual(4, len(q["options"]))
            self.assertNotIn("unverified", q)
            self.assertTrue(q["sources"] and all(s["url"].startswith("https://") for s in q["sources"]), q["id"])

    def test_the_answers_are_what_the_jvm_prints(self):
        """Every snippet is compiled for its Java version and run: the marked option must be exactly what it prints."""
        if not (shutil.which("javac") and shutil.which("java")):
            self.skipTest("no JDK")
        for q in QUESTIONS:
            with self.subTest(q["id"]):
                d = Path(tempfile.mkdtemp(prefix="ilab-jc-"))
                (d / "Main.java").write_text(q["code"] + "\n")
                c = subprocess.run(["javac", "--release", str(q["min_java"]), "-d", str(d / "out"), str(d / "Main.java")], capture_output=True, text=True)
                self.assertEqual(0, c.returncode, c.stderr)
                out = subprocess.run(["java", "-cp", str(d / "out"), "Main"], capture_output=True, text=True, timeout=30).stdout.strip()
                self.assertEqual(q["options"][q["answer"][0]]["en"], out)


class VersionFilterTest(unittest.TestCase):
    POOL = [cand("a17", 17), cand("b17", 17), cand("c21", 21), cand("d25", 25)]

    def build(self, version):
        e = ex.build({"modules": ["java-cert"], "language": "java", "version": version, "counts": {"java-cert": 10}, "avoid_recent": False}, self.POOL, now=1.0)
        return sorted(r["id"] for r in e["sections"][0]["items"])

    def test_a_question_needs_at_least_its_java_version(self):
        self.assertEqual(["a17", "b17"], self.build(17))
        self.assertEqual(["a17", "b17", "c21"], self.build(21))
        self.assertEqual(["a17", "b17", "c21", "d25"], self.build(25))

    def test_the_module_is_java_only(self):
        e = ex.build({"modules": ["java-cert"], "language": "python"}, self.POOL, now=1.0)
        self.assertEqual([], e["sections"])


class ThroughTheApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def test_the_module_is_listed_and_a_java_17_simulation_only_has_17_questions(self):
        _, mods = self.c.get("/api/modules")
        self.assertEqual(12, next(m["count"] for m in mods["modules"] if m["id"] == "java-cert"))
        st, e = self.c.post("/api/exams", {"seniority": "mid", "language": "java", "version": 17, "modules": ["java-cert"], "counts": {"java-cert": 20}, "banks": [], "lang": "en"})
        self.assertEqual(200, st, e)
        items = e["sections"][0]["items"]
        self.assertEqual(6, len(items))                                              # the six Java 17 questions of the free set
        self.assertTrue(all(i["code"] and i["type"] == "mcq" for i in items))        # the snippet reaches the page
        _, stored = self.c.get(f"/api/exams/{e['id']}")
        self.assertTrue(all("jcert-17-" in json.dumps(i) or i["code"] for i in stored["sections"][0]["items"]))


if __name__ == "__main__":
    unittest.main()
