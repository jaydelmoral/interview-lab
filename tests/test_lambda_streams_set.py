"""Spec 0022: ten exercises on lambdas and streams (030 to 039), loaded from the set of exercises that the owner brought on 2026-12-18. The facts and the files of each
exercise, the labels (four of them say where the idea was met), the content rules, their place on the *Streams and lambdas* path, and (with a JDK) the hidden tests
against the reference, the template, wrong solutions and different correct ones."""
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tests.helpers import ROOT, RunningServer

sys.path.insert(0, str(ROOT / "grader"))
import grade as G  # noqa: E402

PATH_FILE = ROOT / "bank" / "paths" / "streams-and-lambdas.json"
TEXTS = ("problem.md", "problem.es.md", "guide.json", "starter.java", "Harness.java", "reference/Solution.java")
HAS_JDK = bool(shutil.which("javac") and shutil.which("java"))
PS, REL, LNG = "Problem solving", "Reliability", "Language knowledge"
RECORD = "record Transaction(int id, String customer, int amount, String status) { }"

# id: what the spec says of it (the order of the tests is the order of the file)
SET = {
    "030-number-check-factories": dict(
        level="easy", minutes=15, platform="HackerRank", tags={"lambdas", "functional-interface"},
        methods=("isEven", "isPerfectSquare", "hasDistinctDigits", "runChecks"), declares=("interface NumberCheck {", "boolean check(int n);"),
        tests=(("small", PS, 50), ("big_square", PS, 40), ("negatives", REL, 30), ("zero", REL, 20), ("unknown_type", REL, 20), ("lambda", LNG, 40)), static="lambda"),
    "031-operator-table-with-lambdas": dict(
        level="easy", minutes=15, platform="CodeSignal", tags={"lambdas", "hashmap"},
        methods=("operations", "evaluate"), declares=("interface Operation {", "int apply(int a, int b);"),
        tests=(("small", PS, 50), ("bulk", PS, 40), ("empty", REL, 20), ("negative_division", REL, 20), ("unknown_operator", REL, 30), ("no_switch", LNG, 40)), static="no_switch"),
    "032-top-customer-by-successful-spend": dict(
        level="easy", minutes=15, platform="CodeInterview", tags={"streams", "groupingBy"},
        methods=("topCustomer",), declares=(RECORD,),
        tests=(("small", PS, 50), ("ignores_failed", PS, 40), ("large", PS, 40), ("tie", REL, 30), ("none", REL, 20), ("grouping", LNG, 30)), static="grouping"),
    "033-customer-spend-ranking": dict(
        level="medium", minutes=20, platform="CodeInterview", tags={"streams", "comparator-chaining"},
        methods=("spendRanking",), declares=(RECORD,),
        tests=(("small", PS, 50), ("large", PS, 50), ("ties", REL, 40), ("failed_only", REL, 20), ("empty", REL, 20), ("comparator", LNG, 30)), static="comparator"),
    "034-longest-word-per-initial": dict(
        level="medium", minutes=20, platform="", tags={"streams", "collectingAndThen"},
        methods=("longestByInitial",), declares=(),
        tests=(("small", PS, 50), ("mixed_case", PS, 40), ("tie", REL, 40), ("empty", REL, 30), ("sorted", REL, 20), ("values_are_strings", LNG, 20)), static=None),
    "035-first-repeated-word": dict(
        level="easy", minutes=15, platform="", tags={"streams", "findFirst"},
        methods=("firstRepeatedWord",), declares=(),
        tests=(("small", PS, 50), ("second_occurrence", PS, 40), ("large", PS, 40), ("null_blank", REL, 30), ("spaces", REL, 20), ("find_first", LNG, 20)), static="find_first"),
    "036-top-k-frequent-characters": dict(
        level="medium", minutes=20, platform="", tags={"streams", "limit"},
        methods=("topKChars",), declares=(),
        tests=(("small", PS, 50), ("large", PS, 50), ("ties", REL, 30), ("k_and_empty", REL, 20), ("spaces_case", REL, 20), ("limit", LNG, 20)), static="limit"),
    "037-split-sensor-readings": dict(
        level="easy", minutes=15, platform="", tags={"streams", "partitioningBy"},
        methods=("splitReadings",), declares=(),
        tests=(("small", PS, 50), ("large", PS, 40), ("bounds", REL, 30), ("empty", REL, 30), ("all_valid", REL, 20), ("partitioning", LNG, 30)), static="partitioning"),
    "038-composable-password-rules": dict(
        level="medium", minutes=25, platform="", tags={"lambdas", "predicate"},
        methods=("toPredicate", "validPasswords"), declares=(),
        tests=(("small", PS, 50), ("min_len", PS, 30), ("large", PS, 40), ("no_rules", REL, 30), ("unknown_rule", REL, 20), ("combine", LNG, 40)), static="combine"),
    "039-function-pipeline": dict(
        level="medium", minutes=25, platform="", tags={"lambdas", "function"},
        methods=("toFunction", "runPipeline"), declares=(),
        tests=(("small", PS, 50), ("order", PS, 40), ("empty", REL, 20), ("negatives", REL, 20), ("unknown_step", REL, 20), ("combine", LNG, 40)), static="combine"),
}
LABELS = {"030-number-check-factories": "HackerRank", "031-operator-table-with-lambdas": "CodeSignal",
          "032-top-customer-by-successful-spend": "CodeInterview", "033-customer-spend-ranking": "CodeInterview"}
PATH = ["029-raffle-ticket-rules", "030-number-check-factories", "031-operator-table-with-lambdas", "015-leading-digit-filter", "016-even-readings-filter",
        "037-split-sensor-readings", "013-longest-string-first", "035-first-repeated-word", "032-top-customer-by-successful-spend", "018-revenue-by-region",
        "033-customer-spend-ranking", "034-longest-word-per-initial", "019-top-words", "036-top-k-frequent-characters", "038-composable-password-rules",
        "039-function-pipeline", "101-predice-la-salida"]
PLATFORMS = r"codesignal|leetcode|hackerrank|codeinterview|codility|testdome|codewars|geeksforgeeks|glassdoor|coderbyte"


def folder(pid):
    return ROOT / "problems" / pid


def meta(pid):
    return json.loads((folder(pid) / "meta.json").read_text(encoding="utf-8"))


def text(pid, name):
    return (folder(pid) / name).read_text(encoding="utf-8")


class FactsAndFilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.listed = {p["id"]: p for p in cls.srv.client.get("/api/problems")[1]}
        spec = importlib.util.spec_from_file_location("ilab_validate_22", ROOT / "tools" / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def test_the_list_says_what_the_spec_says(self):
        for pid, want in SET.items():
            with self.subTest(pid):
                p = self.listed[pid]
                self.assertEqual((want["level"], want["minutes"], "coding", "java", want["platform"]),
                                 (p["difficulty"], p["time_limit_min"], p["module"], p["language"], p["platform"]))
                self.assertTrue(want["tags"] <= set(p["tags"]), p["tags"])
                self.assertTrue(p["has_es"])                                                            # both languages

    def test_every_exercise_has_the_files_of_the_others_and_a_guide_in_both_languages(self):
        for pid in SET:
            with self.subTest(pid):
                for name in TEXTS + ("meta.json",):
                    self.assertTrue((folder(pid) / name).is_file(), name)
                guide = json.loads(text(pid, "guide.json"))
                self.assertEqual(3, len(guide["hints"]))                                                # three graded hints
                for hint in guide["hints"]:
                    self.assertTrue(hint["es"].strip() and hint["en"].strip())
                for key in ("approach", "complexity"):
                    self.assertTrue(guide[key]["es"].strip() and guide[key]["en"].strip(), key)
                self.assertEqual("draft", guide["review"]["status"])                                    # a person reviews it before it is anything else
                self.assertEqual(17, meta(pid)["min_java"])                                             # records, switch expressions, Stream.toList(): Java 17

    def test_the_hidden_tests_are_the_six_of_the_spec_in_their_categories_with_their_points(self):
        for pid, want in SET.items():
            with self.subTest(pid):
                tests = meta(pid)["tests"]
                self.assertEqual(want["tests"], tuple((t["id"], t["category"], t["points"]) for t in tests))
                self.assertEqual({PS, REL, LNG}, {t["category"] for t in tests})                        # every category is asked
                for t in tests:
                    self.assertTrue(all(t[k].strip() for k in ("title", "fail_why", "fail_how", "fail_why_en", "fail_how_en")), t["id"])
                self.assertEqual(["small"], [t["id"] for t in tests if t.get("sample")])                # Run executes the statement's examples, never an edge case
                self.assertNotIn("io", meta(pid))                                                       # methods and types of their own: no typed inputs

    def test_the_only_static_check_is_the_language_test_and_the_one_without_it_checks_the_type_at_run_time(self):
        for pid, want in SET.items():
            with self.subTest(pid):
                checks = meta(pid).get("static_checks", {})
                self.assertEqual({want["static"]} if want["static"] else set(), set(checks))
                if want["static"]:
                    self.assertEqual(LNG, next(t["category"] for t in meta(pid)["tests"] if t["id"] == want["static"]))
                    clean = G.strip_comments(text(pid, "starter.java"))
                    self.assertFalse(re.search(checks[want["static"]], clean), "the template must not satisfy the language test")

    def test_the_statements_the_signature_and_the_files_use_the_same_names_in_both_languages(self):
        for pid, want in SET.items():
            with self.subTest(pid):
                for name in ("problem.md", "problem.es.md"):
                    statement = text(pid, name)
                    for method in want["methods"]:
                        self.assertRegex(statement, r"`static [^`]*\b" + method + r"\(", f"{name}: the specification of {method}")      # not only somewhere in the text
                    for declaration in want["declares"]:
                        self.assertIn(declaration, statement, f"{name}: {declaration}")                                                 # the type that the template gives is shown
                for method in want["methods"]:
                    self.assertIn(method + "(", meta(pid)["signature"])
                    self.assertRegex(text(pid, "starter.java"), r"static [^\n]*\b" + method + r"\(")
                    self.assertRegex(text(pid, "reference/Solution.java"), r"static [^\n]*\b" + method + r"\(")
                    self.assertIn("Solution." + method + "(", text(pid, "Harness.java"))
                for declaration in want["declares"]:                                                    # the student writes the code, not the types that the template gives
                    for name in ("starter.java", "reference/Solution.java"):
                        self.assertIn(declaration, text(pid, name), f"{name}: {declaration}")

    def test_the_validator_finds_no_error_and_no_warning_in_any_of_them(self):
        for pid in SET:
            with self.subTest(pid):                                                                     # (without the JVM; tools/validate.py in CI runs the reference)
                self.assertEqual([], self.validate.validate(folder(pid), False))


class StaticChecksTest(unittest.TestCase):
    """What each language test accepts and what it does not: the rules are in meta.json, and these are the snippets that decide the points."""
    ACCEPT = {
        "030-number-check-factories": ["return n -> n % 2 != 0;", "return Solution::isPrime;", "NumberCheck c = (n) -> n > 0;", "x -> { return true; }"],
        "031-operator-table-with-lambdas": ["return Map.of('+', (a, b) -> a + b);", "table.put('+', Integer::sum);", "new HashMap<>() {{ put('+', (a, b) -> a + b); }}"],
        "032-top-customer-by-successful-spend": ["Collectors.groupingBy(Transaction::customer, Collectors.summingInt(Transaction::amount))",
                                                 "Collectors.toMap(Transaction::customer, Transaction::amount, Integer::sum)",
                                                 "groupingBy(Transaction::customer, Collectors.reducing(0, Transaction::amount, Integer::sum))"],
        "033-customer-spend-ranking": [".thenComparing(Map.Entry.comparingByKey())", ".thenComparingInt(Transaction::id)"],
        "035-first-repeated-word": [".filter(w -> !seen.add(w)).findFirst()"],
        "036-top-k-frequent-characters": [".limit(k)", ".limit (k)"],
        "037-split-sensor-readings": ["Collectors.partitioningBy(r -> r >= min && r <= max)"],
        "038-composable-password-rules": [".reduce(s -> true, Predicate::and)", "all = all.and(toPredicate(rule));", "rules.stream().map(Solution::toPredicate).allMatch(p -> p.test(c))"],
        "039-function-pipeline": [".reduce(Function.identity(), Function::andThen)", "g.compose(f)", "pipeline = pipeline.andThen(toFunction(step));"],
    }
    REJECT = {
        "030-number-check-factories": ["return new NumberCheck() { public boolean check(int n) { return n % 2 == 0; } };",
                                       'String label = switch (q) { case 1 -> "EVEN"; case 2 -> "SQUARE"; default -> throw new IllegalArgumentException(); };'],      # a switch arrow is not a lambda
        "031-operator-table-with-lambdas": ["switch (op) { case '+': return a + b; }  Map.of('+', (a, b) -> a + b);",                                              # any switch fails it
                                            "table.put('+', new Operation() { public int apply(int a, int b) { return a + b; } });",                               # no lambda at all
                                            "if (op == '+') return a + b;"],
        "032-top-customer-by-successful-spend": ["totals.merge(t.customer(), t.amount(), Integer::sum);", "Collectors.groupingBy(Transaction::customer, Collectors.counting())"],
        "033-customer-spend-ranking": ["(x, y) -> x.getValue() != y.getValue() ? y.getValue() - x.getValue() : x.getKey().compareTo(y.getKey())"],
        "035-first-repeated-word": ["for (String w : words) if (!seen.add(w)) return w;"],
        "036-top-k-frequent-characters": [".toList().subList(0, Math.min(k, list.size()))", "for (int i = 0; i < k; i++) top.add(sorted.get(i));"],
        "037-split-sensor-readings": ["Collectors.groupingBy(r -> r >= min && r <= max)", "if (r >= min && r <= max) valid.add(r); else invalid.add(r);"],
        "038-composable-password-rules": ["for (Predicate<String> p : predicates) if (!p.test(c)) { ok = false; }", "Predicate<String> all = s -> true;"],
        "039-function-pipeline": ["for (String step : steps) value = toFunction(step).apply(value);"],
    }

    def rule(self, pid):
        return meta(pid)["static_checks"][SET[pid]["static"]]

    def test_each_language_test_accepts_the_ways_that_it_is_about(self):
        for pid, snippets in self.ACCEPT.items():
            for snippet in snippets:
                with self.subTest(pid=pid, snippet=snippet):
                    self.assertTrue(re.search(self.rule(pid), snippet))

    def test_and_does_not_accept_the_others(self):
        for pid, snippets in self.REJECT.items():
            for snippet in snippets:
                with self.subTest(pid=pid, snippet=snippet):
                    self.assertFalse(re.search(self.rule(pid), snippet))

    def test_every_exercise_that_has_a_language_test_is_covered_here(self):
        with_check = {pid for pid, want in SET.items() if want["static"]}
        self.assertEqual(with_check, set(self.ACCEPT))
        self.assertEqual(with_check, set(self.REJECT))


class OwnWordingTest(unittest.TestCase):
    """The content guidelines: a platform is only a label, and the data of an exercise that comes from one is ours."""

    def test_the_name_of_a_platform_is_only_a_label_never_in_the_texts(self):
        for pid in SET:
            with self.subTest(pid):
                for name in TEXTS:
                    self.assertNotRegex(text(pid, name).lower(), PLATFORMS, name)
                texts = json.dumps({k: v for k, v in meta(pid).items() if k != "platform"}, ensure_ascii=False).lower()
                self.assertNotRegex(texts, PLATFORMS)

    def test_four_of_them_say_where_the_idea_was_met_and_the_others_say_nothing(self):
        for pid in SET:
            self.assertEqual(LABELS.get(pid), meta(pid).get("platform"), pid)

    def test_the_transactions_use_customers_and_amounts_of_our_own(self):
        for pid in ("032-top-customer-by-successful-spend", "033-customer-spend-ranking"):
            for name in TEXTS + ("meta.json",):
                self.assertNotRegex(text(pid, name), r"\bC1\d\d\b|\"C[0-9]\"|\bC9\b", f"{pid}/{name}")               # the customers of the set that the owner brought
            self.assertIn('"N20"', text(pid, "problem.md"))                                                         # the example of the statement

    def test_they_say_who_wrote_them_and_under_which_licence_like_the_others(self):
        for pid in SET:
            m = meta(pid)
            self.assertEqual(("CC-BY-4.0", "original"), (m["license"], m["origin"]), pid)
            self.assertIn("Claude (Anthropic)", m["author"], pid)


class PathTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("ilab_validate_22p", ROOT / "tools" / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def test_the_ten_are_on_streams_and_lambdas_in_a_ramp_from_the_easy_ones_to_the_medium_ones(self):
        path = json.loads(PATH_FILE.read_text(encoding="utf-8"))
        self.assertEqual(PATH, path["exercises"])
        self.assertEqual(len(path["exercises"]), len(set(path["exercises"])))
        self.assertTrue(set(SET) <= set(path["exercises"]))
        levels = [{"jr": 0, "mid": 1, "sr": 2}[meta(pid)["level"]] for pid in path["exercises"] if (ROOT / "problems" / pid / "meta.json").is_file() and "level" in meta(pid)]
        self.assertEqual(sorted(levels), levels)                                                                # never down: the easy ones, then the medium ones

    def test_the_server_serves_them_in_that_order(self):
        srv = RunningServer()
        self.addCleanup(srv.close)
        status, body = srv.client.get("/api/paths")
        self.assertEqual(200, status)
        served = next(p for p in body["paths"] if p["id"] == "streams-and-lambdas")
        self.assertEqual(PATH, served["exercises"])

    def test_the_validator_finds_no_error_in_the_paths(self):
        for name, issues in self.validate.validate_paths(home=Path(tempfile.mkdtemp(prefix="ilab-paths-"))):          # not the real workspace
            self.assertEqual([], issues, name)                                                          # a path is a ramp, and every built-in exercise is on one


def reference(pid):
    return text(pid, "reference/Solution.java")


def with_method(source, name, new):
    """The source with the whole method `name` replaced by `new` (methods are written with four spaces of indentation)."""
    pattern = re.compile(r"    static [^\n]*\b" + re.escape(name) + r"\([^\n]*\{\n.*?\n    \}\n", re.S)
    assert pattern.search(source), name
    return pattern.sub(lambda m: new.rstrip("\n") + "\n", source, count=1)


def sub(pid, old, new):
    source = reference(pid)
    assert old in source, f"{pid}: {old!r}"
    return source.replace(old, new, 1)


def grade(pid, source):
    path = Path(tempfile.mkdtemp(prefix="ilab-set22-")) / "Solution.java"
    path.write_text(source, encoding="utf-8")
    return G.grade(pid, path, lang="en")


def failed(report):
    return {t["id"] for t in report["tests"] if not t["passed"]}


A, B, C, D, E, F, G_, H, I, J = SET            # the ten ids, in order
# (id, what the mistake is, the source, the tests that must fail): each one is written to be noticed by a test of its own
WRONG = [
    (A, "an odd number is told by the remainder 1: the negative ones look even", sub(A, "return n -> n % 2 == 0;", "return n -> n % 2 != 1;"), {"negatives"}),
    (A, "an unknown type gets a made-up label", sub(A, 'default -> throw new IllegalArgumentException("Unknown check type: " + query[0]);', 'default -> "UNKNOWN";'), {"unknown_type"}),
    (A, "zero is not a square", sub(A, "if (n < 0) return false;", "if (n <= 0) return false;"), {"zero"}),
    (B, "the subtraction is reversed", sub(B, "'-', (a, b) -> a - b,", "'-', (a, b) -> b - a,"), {"small"}),
    (B, "the division rounds down (Math.floorDiv) instead of toward zero", sub(B, "'/', (a, b) -> a / b);", "'/', (a, b) -> Math.floorDiv(a, b));"), {"negative_division"}),
    (B, "an unknown operator is skipped", sub(B, 'if (operation == null) throw new IllegalArgumentException("Unknown operator: " + ops[i]);', "if (operation == null) continue;"), {"unknown_operator"}),
    (C, "the failed transactions are added too", sub(C, '                .filter(t -> "SUCCESS".equals(t.status()))\n', ""), {"ignores_failed"}),
    (C, "the status is compared with ==", sub(C, '.filter(t -> "SUCCESS".equals(t.status()))', '.filter(t -> t.status() == "SUCCESS")'), {"ignores_failed"}),
    (C, "a tie goes to the larger ID", sub(C, ".thenComparing(Map.Entry.comparingByKey());", ".thenComparing(Map.Entry.<String, Integer>comparingByKey().reversed());"), {"tie"}),
    (C, "an empty string instead of null", sub(C, ".orElse(null);", '.orElse("");'), {"none"}),
    (C, "every total is recomputed by scanning the whole list (it does not end in time)", with_method(reference(C), "topCustomer", """    static String topCustomer(List<Transaction> txs) {
        String best = null;
        int bestTotal = -1;
        for (Transaction t : txs) {
            if (!"SUCCESS".equals(t.status())) continue;
            int total = 0;
            for (Transaction u : txs) if ("SUCCESS".equals(u.status()) && u.customer().equals(t.customer())) total += u.amount();
            if (total > bestTotal || (total == bestTotal && t.customer().compareTo(best) < 0)) { best = t.customer(); bestTotal = total; }
        }
        return best;
    }
"""), {"large"}),
    (D, "the ranking comes out ascending", sub(D, "comparingByValue().reversed()", "comparingByValue()"), {"small"}),
    (D, "a tie is not broken", sub(D, "\n                        .thenComparing(Map.Entry.comparingByKey())", ""), {"ties"}),
    (D, "the failed transactions are added too", sub(D, '                .filter(t -> "SUCCESS".equals(t.status()))\n', ""), {"failed_only"}),
    (E, "the initial is case sensitive", sub(E, "Character.toLowerCase(w.charAt(0))", "w.charAt(0)"), {"mixed_case"}),
    (E, "a HashMap instead of a TreeMap", sub(E, "TreeMap::new", "HashMap::new"), {"sorted"}),
    (E, "the empty strings are not left out", sub(E, "                .filter(w -> !w.isEmpty())\n", ""), {"empty"}),
    (F, "the text is case sensitive", sub(F, "text.trim().toLowerCase().split", "text.trim().split"), {"small"}),
    (F, "null is not handled", sub(F, "if (text == null || text.isBlank()) return \"\";", "if (text.isBlank()) return \"\";"), {"null_blank"}),
    (F, "the words are split on a single space", sub(F, 'split("\\\\s+")', 'split(" ")'), {"spaces"}),
    (F, "every word is compared with the previous ones in a list (it does not end in time)", with_method(reference(F), "firstRepeatedWord", """    static String firstRepeatedWord(String text) {
        if (text == null || text.isBlank()) return "";
        List<String> seen = new ArrayList<>();
        for (String word : text.trim().toLowerCase().split("\\\\s+")) {
            if (seen.contains(word)) return word;
            seen.add(word);
        }
        return "";
    }
"""), {"large"}),
    (G_, "the spaces are counted", sub(G_, "                .filter(c -> c != ' ')\n", ""), {"spaces_case"}),
    (G_, "a tie is not broken", sub(G_, "\n                        .thenComparing(Map.Entry.comparingByKey())", ""), {"ties"}),
    (G_, "subList(0, k) with fewer than k distinct characters", with_method(reference(G_), "topKChars", """    static List<Character> topKChars(String s, int k) {
        Map<Character, Long> frequency = s.chars().filter(c -> c != ' ').mapToObj(c -> (char) c).collect(Collectors.groupingBy(Function.identity(), Collectors.counting()));
        List<Character> sorted = frequency.entrySet().stream()
                .sorted(Map.Entry.<Character, Long>comparingByValue().reversed().thenComparing(Map.Entry.comparingByKey()))
                .map(Map.Entry::getKey).collect(Collectors.toList());
        return sorted.subList(0, k);
    }
"""), {"k_and_empty"}),
    (H, "the limits of the range are left out", sub(H, "r >= min && r <= max", "r > min && r < max"), {"bounds"}),
    (H, "groupingBy leaves the empty group without a key", sub(H, "Collectors.partitioningBy(", "Collectors.groupingBy("), {"empty", "all_valid"}),
    (I, "any rule is enough", sub(I, ".reduce(s -> true, Predicate::and)", ".reduce(s -> false, Predicate::or)"), {"small"}),
    (I, "MIN_LEN needs strictly more", sub(I, "s.length() >= minimum", "s.length() > minimum"), {"min_len"}),
    (I, "with no rules nobody is valid", sub(I, ".reduce(s -> true, Predicate::and)", ".reduce(s -> false, Predicate::and)"), {"no_rules"}),
    (I, "an unknown rule is ignored", sub(I, 'default -> throw new IllegalArgumentException("Unknown rule: " + rule);', "default -> s -> true;"), {"unknown_rule"}),
    (J, "compose runs the steps backwards", sub(J, "Function::andThen", "Function::compose"), {"order"}),
    (J, "an empty list of steps fails (Optional.get)", sub(J, ".reduce(Function.identity(), Function::andThen);", ".reduce(Function::andThen).get();"), {"empty"}),
    (J, "the subtraction is reversed", sub(J, 'case "SUB" -> x -> x - Integer.parseInt(parts[1]);', 'case "SUB" -> x -> Integer.parseInt(parts[1]) - x;'), {"negatives"}),
    (J, "an unknown step is the identity", sub(J, 'default -> throw new IllegalArgumentException("Unknown step: " + step);', "default -> x -> x;"), {"unknown_step"}),
]
# (id, how it is written, the source, the tests that fail: none unless it is right but not in the way that the language test asks for)
CORRECT = [
    (A, "a bit trick and Math.sqrt for the square", sub(A, "return n -> n % 2 == 0;", "return n -> (n & 1) == 0;").replace(
        "            long root = (long) Math.sqrt(n);\n            return root * root == n || (root + 1) * (root + 1) == n;", "            return Math.sqrt(n) % 1 == 0;"), set()),
    (A, "anonymous classes: right, but they are not lambdas", """import java.util.*;

@FunctionalInterface
interface NumberCheck {
    boolean check(int n);
}

class Solution {
    static NumberCheck isEven() {
        return new NumberCheck() { public boolean check(int n) { return n % 2 == 0; } };
    }

    static NumberCheck isPerfectSquare() {
        return new NumberCheck() { public boolean check(int n) { if (n < 0) return false; long r = (long) Math.sqrt(n); return r * r == n || (r + 1) * (r + 1) == n; } };
    }

    static NumberCheck hasDistinctDigits() {
        return new NumberCheck() { public boolean check(int n) { String d = String.valueOf(Math.abs((long) n)); return d.chars().distinct().count() == d.length(); } };
    }

    static List<String> runChecks(int[][] queries) {
        List<String> labels = new ArrayList<>();
        for (int[] q : queries) {
            String label = switch (q[0]) {
                case 1 -> isEven().check(q[1]) ? "EVEN" : "ODD";
                case 2 -> isPerfectSquare().check(q[1]) ? "SQUARE" : "NOT SQUARE";
                case 3 -> hasDistinctDigits().check(q[1]) ? "DISTINCT" : "REPEATED";
                default -> throw new IllegalArgumentException("Unknown check type: " + q[0]);
            };
            labels.add(label);
        }
        return labels;
    }
}
""", {"lambda"}),
    (B, "a HashMap built with double-brace initialisation", with_method(reference(B), "operations", """    static Map<Character, Operation> operations() {
        return new HashMap<>() {{
            put('+', (a, b) -> a + b);
            put('-', (a, b) -> a - b);
            put('*', (a, b) -> a * b);
            put('/', (a, b) -> a / b);
        }};
    }
"""), set()),
    (B, "a switch: right, but the operations are not in the map", with_method(reference(B), "evaluate", """    static int[] evaluate(int[] a, char[] ops, int[] b) {
        int[] results = new int[a.length];
        for (int i = 0; i < a.length; i++) {
            switch (ops[i]) {
                case '+': results[i] = a[i] + b[i]; break;
                case '-': results[i] = a[i] - b[i]; break;
                case '*': results[i] = a[i] * b[i]; break;
                case '/': results[i] = a[i] / b[i]; break;
                default: throw new IllegalArgumentException("Unknown operator: " + ops[i]);
            }
        }
        return results;
    }
"""), {"no_switch"}),
    (C, "toMap with a merge function", with_method(reference(C), "topCustomer", """    static String topCustomer(List<Transaction> txs) {
        Map<String, Integer> totals = txs.stream()
                .filter(t -> t.status().equals("SUCCESS"))
                .collect(Collectors.toMap(Transaction::customer, Transaction::amount, Integer::sum));
        if (totals.isEmpty()) return null;
        return Collections.max(totals.entrySet(), Comparator.<Map.Entry<String, Integer>>comparingInt(Map.Entry::getValue)
                .thenComparing(Map.Entry::getKey, Comparator.reverseOrder())).getKey();
    }
"""), set()),
    (C, "a loop with HashMap.merge: right, but no grouping collector", with_method(reference(C), "topCustomer", """    static String topCustomer(List<Transaction> txs) {
        Map<String, Integer> totals = new HashMap<>();
        for (Transaction t : txs) if ("SUCCESS".equals(t.status())) totals.merge(t.customer(), t.amount(), Integer::sum);
        String best = null;
        for (Map.Entry<String, Integer> e : totals.entrySet()) {
            if (best == null || e.getValue() > totals.get(best) || (e.getValue().equals(totals.get(best)) && e.getKey().compareTo(best) < 0)) best = e.getKey();
        }
        return best;
    }
"""), {"grouping"}),
    (D, "toMap, a list and a sort with thenComparing", with_method(reference(D), "spendRanking", """    static List<String> spendRanking(List<Transaction> txs) {
        Map<String, Integer> totals = txs.stream()
                .filter(t -> t.status().equals("SUCCESS"))
                .collect(Collectors.toMap(Transaction::customer, Transaction::amount, Integer::sum));
        List<Map.Entry<String, Integer>> entries = new ArrayList<>(totals.entrySet());
        entries.sort(Map.Entry.<String, Integer>comparingByValue(Comparator.reverseOrder()).thenComparing(Map.Entry.comparingByKey()));
        List<String> lines = new ArrayList<>();
        for (Map.Entry<String, Integer> e : entries) lines.add(e.getKey() + "=" + e.getValue());
        return lines;
    }
"""), set()),
    (D, "a hand-written comparator: right, but not chained", with_method(reference(D), "spendRanking", """    static List<String> spendRanking(List<Transaction> txs) {
        Map<String, Integer> totals = new HashMap<>();
        for (Transaction t : txs) if ("SUCCESS".equals(t.status())) totals.merge(t.customer(), t.amount(), Integer::sum);
        List<Map.Entry<String, Integer>> entries = new ArrayList<>(totals.entrySet());
        entries.sort((x, y) -> {
            int byTotal = Integer.compare(y.getValue(), x.getValue());
            return byTotal != 0 ? byTotal : x.getKey().compareTo(y.getKey());
        });
        List<String> lines = new ArrayList<>();
        for (Map.Entry<String, Integer> e : entries) lines.add(e.getKey() + "=" + e.getValue());
        return lines;
    }
"""), {"comparator"}),
    (E, "a loop with a TreeMap", with_method(reference(E), "longestByInitial", """    static Map<Character, String> longestByInitial(String[] words) {
        Map<Character, String> best = new TreeMap<>();
        for (String word : words) {
            if (word.isEmpty()) continue;
            char initial = Character.toLowerCase(word.charAt(0));
            String current = best.get(initial);
            if (current == null || word.length() > current.length()) best.put(initial, word);
        }
        return best;
    }
"""), set()),
    (F, "a set filled by hand and a loop: right, but no findFirst", with_method(reference(F), "firstRepeatedWord", """    static String firstRepeatedWord(String text) {
        if (text == null || text.trim().isEmpty()) return "";
        Set<String> seen = new HashSet<>();
        for (String word : text.trim().toLowerCase().split("\\\\s+")) {
            if (!seen.add(word)) return word;
        }
        return "";
    }
"""), {"find_first"}),
    (G_, "an array of counts", with_method(reference(G_), "topKChars", """    static List<Character> topKChars(String s, int k) {
        int[] counts = new int[65_536];
        for (int i = 0; i < s.length(); i++) counts[s.charAt(i)]++;
        counts[' '] = 0;
        return IntStream.range(0, counts.length).filter(c -> counts[c] > 0).boxed()
                .sorted((x, y) -> counts[x] != counts[y] ? Integer.compare(counts[y], counts[x]) : Integer.compare(x, y))
                .limit(k).map(c -> (char) (int) c).collect(Collectors.toList());
    }
"""), set()),
    (G_, "subList instead of limit: right, but it is not limit", with_method(reference(G_), "topKChars", """    static List<Character> topKChars(String s, int k) {
        Map<Character, Integer> counts = new HashMap<>();
        for (char c : s.toCharArray()) if (c != ' ') counts.merge(c, 1, Integer::sum);
        List<Character> chars = new ArrayList<>(counts.keySet());
        chars.sort((x, y) -> counts.get(x).equals(counts.get(y)) ? Character.compare(x, y) : Integer.compare(counts.get(y), counts.get(x)));
        return chars.subList(0, Math.min(k, chars.size()));
    }
"""), {"limit"}),
    (H, "IntStream.of and a downstream collector", with_method(reference(H), "splitReadings", """    static Map<Boolean, List<Integer>> splitReadings(int[] readings, int min, int max) {
        return IntStream.of(readings).boxed().collect(Collectors.partitioningBy(r -> min <= r && r <= max, Collectors.toList()));
    }
"""), set()),
    (H, "a loop with two lists: right, but not partitioningBy", with_method(reference(H), "splitReadings", """    static Map<Boolean, List<Integer>> splitReadings(int[] readings, int min, int max) {
        List<Integer> valid = new ArrayList<>(), invalid = new ArrayList<>();
        for (int r : readings) (r >= min && r <= max ? valid : invalid).add(r);
        Map<Boolean, List<Integer>> result = new HashMap<>();
        result.put(true, valid);
        result.put(false, invalid);
        return result;
    }
"""), {"partitioning"}),
    (I, "reduce without an identity and orElse", with_method(reference(I), "validPasswords", """    static List<String> validPasswords(List<String> candidates, List<String> rules) {
        Predicate<String> all = rules.stream().map(Solution::toPredicate).reduce(Predicate::and).orElse(s -> true);
        return candidates.stream().filter(all).collect(Collectors.toList());
    }
"""), set()),
    (I, "an if per rule: right, but the rules are not combined", with_method(reference(I), "validPasswords", """    static List<String> validPasswords(List<String> candidates, List<String> rules) {
        List<Predicate<String>> predicates = new ArrayList<>();
        for (String rule : rules) predicates.add(toPredicate(rule));
        List<String> valid = new ArrayList<>();
        for (String candidate : candidates) {
            boolean ok = true;
            for (Predicate<String> p : predicates) if (!p.test(candidate)) { ok = false; break; }
            if (ok) valid.add(candidate);
        }
        return valid;
    }
"""), {"combine"}),
    (J, "a loop that chains andThen", with_method(reference(J), "runPipeline", """    static int runPipeline(int start, List<String> steps) {
        Function<Integer, Integer> pipeline = x -> x;
        for (String step : steps) pipeline = pipeline.andThen(toFunction(step));
        return pipeline.apply(start);
    }
"""), set()),
    (J, "the steps applied one by one: right, but not combined", with_method(reference(J), "runPipeline", """    static int runPipeline(int start, List<String> steps) {
        int value = start;
        for (String step : steps) value = toFunction(step).apply(value);
        return value;
    }
"""), {"combine"}),
]


@unittest.skipUnless(HAS_JDK, "JDK 21 not installed")
class HiddenTestsTest(unittest.TestCase):
    """The hidden tests, against what a student may write. The wider list (more than a hundred solutions) was run for the spec; these are the ones that matter most."""

    @classmethod
    def setUpClass(cls):
        jobs = []
        for pid in SET:
            jobs.append(("reference", pid, reference(pid)))
            jobs.append(("starter", pid, text(pid, "starter.java")))
        jobs += [("wrong", pid, source) for pid, _, source, _ in WRONG]
        jobs += [("correct", pid, source) for pid, _, source, _ in CORRECT]
        with ThreadPoolExecutor(max_workers=3) as pool:                                                 # a JVM per test: three submissions at a time
            reports = list(pool.map(lambda job: grade(job[1], job[2]), jobs))
        cls.reports = {"reference": {}, "starter": {}, "wrong": [], "correct": []}
        for (kind, pid, _), report in zip(jobs, reports):
            if kind in ("reference", "starter"):
                cls.reports[kind][pid] = report
            else:
                cls.reports[kind].append(report)

    def test_every_reference_scores_everything(self):
        for pid, report in self.reports["reference"].items():
            with self.subTest(pid):
                self.assertTrue(report["compile"]["ok"], report["compile"])
                self.assertEqual((sum(t[2] for t in SET[pid]["tests"]),) * 2, (report["score"], report["max"]), failed(report))

    def test_every_template_scores_nothing_and_says_what_is_missing(self):
        for pid, report in self.reports["starter"].items():
            with self.subTest(pid):
                self.assertTrue(report["compile"]["ok"], "the template must compile")
                self.assertEqual(0, report["score"])
                first = next(t for t in report["tests"] if t["id"] == "small")
                self.assertRegex(first["detail"], r"returned null|expected .* but got", pid)             # it says what is missing, not a stack trace

    def test_a_wrong_solution_fails_the_test_written_for_that_mistake(self):
        for (pid, what, _, must_fail), report in zip(WRONG, self.reports["wrong"]):
            with self.subTest(pid=pid, mistake=what):
                self.assertTrue(report["compile"]["ok"], report["compile"])
                self.assertTrue(must_fail <= failed(report), f"failed {sorted(failed(report))}, expected at least {sorted(must_fail)}")
                self.assertLess(report["score"], report["max"])

    def test_other_correct_ways_of_writing_it_score_everything_or_lose_only_the_language_test(self):
        for (pid, how, _, only), report in zip(CORRECT, self.reports["correct"]):
            with self.subTest(pid=pid, way=how):
                self.assertTrue(report["compile"]["ok"], report["compile"])
                self.assertEqual(only, failed(report))


if __name__ == "__main__":
    unittest.main()
