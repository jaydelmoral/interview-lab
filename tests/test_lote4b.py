"""Spec 0004, part 2: the YAML-subset and Dockerfile readers, the rules, and the 'fix the file' exercises."""
import json
import random
import string
import unittest
from pathlib import Path

from interview_lab.domain import configfiles as cf
from tests.helpers import ROOT, RunningServer

IDS = ["ctr-001-dockerfile-hardening", "ctr-002-multistage-build", "ctr-003-k8s-deployment", "ctr-004-compose-stack"]


class YamlSubsetTest(unittest.TestCase):
    def test_nested_mappings_lists_flow_values_and_comments(self):
        d = cf.parse_yaml('a: 1   # one\nb:\n  - x\n  - name: n\n    v: "q # not a comment"\n  - [1, 2, "3"]\nc: {k: v, n: 2}\nd: true\ne: ~\nf: 1.5\n')[0]
        self.assertEqual({"a": 1, "b": ["x", {"name": "n", "v": "q # not a comment"}, [1, 2, "3"]], "c": {"k": "v", "n": 2}, "d": True, "e": None, "f": 1.5}, d)

    def test_documents_and_block_scalars(self):
        docs = cf.parse_yaml("kind: A\nscript: |\n  line1\n  line2\n---\nkind: B\n")
        self.assertEqual(["A", "B"], [d["kind"] for d in docs])
        self.assertEqual("line1\nline2", docs[0]["script"])

    def test_a_list_of_mappings_at_the_same_indent_as_its_key(self):
        self.assertEqual({"items": [{"a": 1}, {"a": 2}]}, cf.parse_yaml("items:\n- a: 1\n- a: 2\n")[0])

    def test_problems_name_their_line(self):
        for text, line in (("a: 1\n\tb: 2", 2), ("a: [1, 2", 1), ("a: 1\nnot a mapping", 2), ("a: 1\n  b: 2", 2), ("a: 1\na: 2", 2), ('a: "open', 1)):
            with self.assertRaises(cf.ConfigError, msg=text) as cm:
                cf.parse_yaml(text)
            self.assertEqual(line, cm.exception.line, text)
        with self.assertRaises(cf.ConfigError):
            cf.parse_yaml("# only a comment\n")

    def test_garbage_never_raises_anything_but_ConfigError(self):
        rnd = random.Random(7)
        alphabet = string.ascii_letters + "  \n-:[]{}#'\"|>~,\t&*!%@"
        for _ in range(400):
            text = "".join(rnd.choice(alphabet) for _ in range(rnd.randint(0, 80)))
            for fn in (cf.parse_yaml, cf.parse_dockerfile):
                try:
                    fn(text)
                except cf.ConfigError:
                    pass


class DockerfileTest(unittest.TestCase):
    def test_continuations_comments_and_case(self):
        ins = cf.parse_dockerfile("# c\nfrom a:1 AS b\nRUN x \\\n  # inner\n  && y\n\nUSER 1000\n")
        self.assertEqual([("FROM", "a:1 AS b", 2), ("RUN", "x && y", 3), ("USER", "1000", 7)], ins)

    def test_a_dockerfile_needs_a_from_and_known_instructions(self):
        for text in ("RUN x", "FROM a:1\nBOGUS y", "", "FROM a:1\nRUN x \\"):
            with self.assertRaises(cf.ConfigError, msg=text):
                cf.parse_dockerfile(text)


class RulesTest(unittest.TestCase):
    def df(self, rule, text, **a):
        return cf.check(rule, cf.parse_dockerfile(text), a)[0]

    def test_dockerfile_rules(self):
        self.assertFalse(self.df("df_from_pinned", "FROM openjdk:latest"))
        self.assertFalse(self.df("df_from_pinned", "FROM openjdk"))
        self.assertTrue(self.df("df_from_pinned", "FROM eclipse-temurin:21-jre"))
        self.assertTrue(self.df("df_from_pinned", "FROM x:1 AS build\nFROM build"))                 # a stage name is not an image
        self.assertFalse(self.df("df_user_nonroot", "FROM a:1\nUSER root"))
        self.assertFalse(self.df("df_user_nonroot", "FROM a:1\n# USER app"))                       # a comment is not an instruction
        self.assertTrue(self.df("df_user_nonroot", "FROM a:1\nUSER app:app"))
        self.assertFalse(self.df("df_exec_form", "FROM a:1\nCMD java -jar x"))
        self.assertTrue(self.df("df_exec_form", 'FROM a:1\nENTRYPOINT ["java"]'))
        self.assertFalse(self.df("df_no_secrets", "FROM a:1\nENV API_TOKEN=abc"))
        self.assertTrue(self.df("df_no_secrets", "FROM a:1\nENV API_TOKEN=$TOKEN\nARG DB_PASSWORD"))
        self.assertFalse(self.df("df_final_slim", "FROM maven:3.9\nFROM maven:3.9-jdk", forbid="maven|jdk"))
        self.assertTrue(self.df("df_multistage", "FROM a:1 AS b\nFROM c:1\nCOPY --from=b /x /y"))
        self.assertFalse(self.df("df_multistage", "FROM a:1 AS b\nFROM c:1"))

    def test_kubernetes_and_compose_rules(self):
        pod = cf.parse_yaml("spec:\n  containers:\n    - name: a\n      image: x:1\n      readinessProbe: {httpGet: {path: /, port: 1}}\n")
        self.assertFalse(cf.check("k8s_probes", pod, {})[0])                                       # no livenessProbe
        self.assertTrue(cf.check("k8s_image_pinned", pod, {})[0])
        self.assertFalse(cf.check("k8s_resources", pod, {})[0])
        comp = cf.parse_yaml("services:\n  db:\n    image: postgres:16\n    ports: ['5432:5432']\n    environment:\n      DB_PASSWORD: x\n")
        self.assertFalse(cf.check("cmp_db_private", comp, {})[0])
        self.assertFalse(cf.check("cmp_no_plain_secret", comp, {})[0])
        self.assertFalse(cf.check("cmp_restart", comp, {})[0])


class ExercisesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def grade(self, pid, text):
        return self.c.post("/api/grade", {"problem": pid, "code": text, "lang": "en"})

    def test_every_reference_scores_everything_and_every_starter_does_not(self):
        for pid in IDS:
            meta = json.loads((ROOT / "problems" / pid / "meta.json").read_text())
            with self.subTest(pid):
                st, rep = self.grade(pid, (ROOT / "problems" / pid / meta["reference_file"]).read_text())
                self.assertEqual((200, rep["max"]), (st, rep["score"]), [t["detail"] for t in rep["tests"] if not t["passed"]])
                st, rep = self.grade(pid, (ROOT / "problems" / pid / meta["starter_file"]).read_text())
                self.assertLess(rep["score"], rep["max"] * 0.5)

    def test_a_file_that_cannot_be_read_is_reported_with_its_line_and_scores_nothing(self):
        st, rep = self.grade("ctr-003-k8s-deployment", "apiVersion: v1\n  kind: broken\n")
        self.assertEqual(200, st)
        self.assertFalse(rep["compile"]["ok"])
        self.assertIn("line 2", rep["compile"]["message"])
        self.assertEqual(0, rep["score"])
        st, rep = self.grade("ctr-001-dockerfile-hardening", "")
        self.assertFalse(rep["compile"]["ok"])

    def test_emptying_or_commenting_out_does_not_earn_points(self):
        st, rep = self.grade("ctr-001-dockerfile-hardening", "FROM eclipse-temurin:21-jre\n# USER app\n# HEALTHCHECK CMD true\n")
        verdict = {t["id"]: t["passed"] for t in rep["tests"]}
        self.assertTrue(verdict["pinned"] and verdict["no_add"])
        self.assertFalse(verdict["nonroot"] or verdict["healthcheck"] or verdict["exec"])

    def test_the_problem_data_has_language_and_starter_and_the_module_is_listed(self):
        st, p = self.c.get("/api/problems/ctr-004-compose-stack?lang=en")
        self.assertEqual((200, "yaml"), (st, p["language"]))
        self.assertIn("postgres:latest", p["starter"])
        self.assertNotIn("service_healthy", p["starter"])                      # the reference does not leave the server
        _, mods = self.c.get("/api/modules")
        self.assertEqual(4, next(m["count"] for m in mods["modules"] if m["id"] == "containers-lab"))
        st, e = self.c.post("/api/exams", {"seniority": "mid", "language": "java", "version": 21, "modules": ["containers-lab"], "counts": {"containers-lab": 2}, "banks": [], "lang": "en"})
        self.assertEqual(200, st, e)
        self.assertEqual(2, len(e["sections"][0]["items"]))

    def test_the_free_practice_list_keeps_only_java_exercises_for_the_java_page(self):
        _, lst = self.c.get("/api/problems")
        self.assertEqual({"java", "sql", "yaml", "dockerfile"}, {p["language"] for p in lst})


class ContainersQuestionsTest(unittest.TestCase):
    QS = json.loads((ROOT / "bank" / "questions" / "containers.json").read_text(encoding="utf-8"))

    def test_the_free_starter_questions(self):
        self.assertEqual(12, len(self.QS))
        for q in self.QS:
            self.assertEqual("containers", q["module"])
            self.assertEqual(4, len({o["en"].lower() for o in q["options"]}), q["id"])
            self.assertTrue(q["sources"] and all(s["url"].startswith("https://") for s in q["sources"]), q["id"])
            self.assertEqual("draft", q["review"]["status"])
        self.assertTrue({"docker", "kubernetes"} <= {t for q in self.QS for t in q["tags"]})

    def test_the_module_is_listed_and_builds_a_section_of_questions(self):
        srv = RunningServer()
        try:
            _, mods = srv.client.get("/api/modules")
            self.assertEqual(12, next(m["count"] for m in mods["modules"] if m["id"] == "containers"))
            st, e = srv.client.post("/api/exams", {"seniority": "jr", "language": "java", "version": 21, "modules": ["containers"], "counts": {"containers": 5}, "banks": [], "lang": "es"})
            self.assertEqual(200, st, e)
            self.assertEqual(5, len(e["sections"][0]["items"]))
            self.assertTrue(all(i["type"] == "mcq" for i in e["sections"][0]["items"]))
        finally:
            srv.close()


if __name__ == "__main__":
    unittest.main()
