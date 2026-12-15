"""Plants each fault trace_behaviors.py exists to catch."""

import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

import trace_behaviors

ENTRY = """### {id} Title

- **Behavior:** When asked, the app shall answer.
- **Proof:** {proof}
- **Source:** Owner, 2026-01-01
- **Status:** {status}
- **Revision:** {revision}
"""


def entry(id="CTX-02", proof="unit", status="active", revision="1"):
    return ENTRY.format(id=id, proof=proof, status=status, revision=revision)


class TraceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)

    def run_trace(self, catalog, *args, tests=None, junit=None, code=None):
        Path("catalog.md").write_text(catalog, encoding="utf-8")
        arguments = ["catalog.md", *args]
        if tests is not None:
            Path("a_test.txt").write_text(tests, encoding="utf-8")
            arguments += ["--tests", "unit=a_test.txt"]
        if junit is not None:
            Path("unit.xml").write_text(junit, encoding="utf-8")
            arguments += ["--junit", "unit=unit.xml"]
        if code is not None:
            Path("app.txt").write_text(code, encoding="utf-8")
            arguments += ["--code", "app.txt"]
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            try:
                code = trace_behaviors.main(arguments)
            except SystemExit as stop:
                code = stop.code
        return code, output.getvalue()

    def test_complete_trace_passes(self):
        code, output = self.run_trace(entry(), tests="it('CTX-02: answers')")
        self.assertEqual(code, 0, output)

    def test_every_citation_form_is_read(self):
        for name in ("CTX-02: x", "def test_ctx_02_x", "a, CTX-02, b"):
            with self.subTest(name):
                self.assertEqual(self.run_trace(entry(), tests=name)[0], 0)
        for name in ("CTX-02@2: x", "def test_ctx_02_r2_x"):
            with self.subTest(name):
                self.assertEqual(self.run_trace(entry(revision="2"), tests=name)[0], 0)

    def test_prefixes_can_have_several_parts(self):
        catalog = entry("WEB-CTX-002")
        for name in ("[WEB-CTX-002] x", "def test_web_ctx_002_x"):
            with self.subTest(name):
                code, output = self.run_trace(
                    catalog, tests=name, code="@behavior WEB-CTX-002"
                )
                self.assertEqual(code, 0, output)

    def test_annotations_are_read_in_any_comment(self):
        catalog = entry() + entry("CTX-03", revision="2")
        for text in (
            "// @behavior CTX-02 CTX-03@2",
            "# @behavior CTX-02, CTX-03@2 keeps drafts private",
            "/**\n * @behavior CTX-02\n * @behavior CTX-03@2\n */",
        ):
            with self.subTest(text):
                code, output = self.run_trace(
                    catalog, "--require-code", tests="CTX-02 CTX-03@2", code=text
                )
                self.assertEqual(code, 0, output)

    def test_annotation_faults_fail(self):
        catalog = entry() + entry("CTX-03", status="retired")
        faults = {
            "CTX-99 is not in the catalog": "@behavior CTX-99",
            "API-01 is not in the catalog": "@behavior CTX-02 API-01",
            "CTX-03 is retired": "@behavior CTX-03",
            "cites CTX-02 revision 2": "@behavior CTX-02@2",
        }
        for message, text in faults.items():
            with self.subTest(message):
                code, output = self.run_trace(catalog, tests="CTX-02", code=text)
                self.assertEqual(code, 1)
                self.assertIn(message, output)

    def test_code_is_required_only_on_request(self):
        unmarked = "// CTX-02 mentioned without the tag"
        self.assertEqual(self.run_trace(entry(), tests="CTX-02", code=unmarked)[0], 0)
        code, output = self.run_trace(
            entry(), "--require-code", tests="CTX-02", code=unmarked
        )
        self.assertEqual(code, 1)
        self.assertIn("CTX-02 has no @behavior annotation in code", output)

    def test_code_must_sit_in_the_entrys_module(self):
        Path("orders").mkdir()
        Path("orders/a.txt").write_text("x")
        owned = entry() + "- **Module:** {}\n"
        here, orders = ("--module", "app=app.txt"), ("--module", "orders=orders/*")
        cases = (
            (owned.format("app"), 0, "0 other findings"),
            (owned.format("orders, app"), 0, "0 other findings"),
            (owned.format("orders"), 1, "app.txt: CTX-02 belongs to orders"),
            (owned.format("billing"), 1, "names an unknown module: billing"),
            (entry(), 1, "needs a Module field"),
        )
        for catalog, expected, message in cases:
            with self.subTest(message):
                code, output = self.run_trace(
                    catalog, *here, *orders, tests="CTX-02", code="@behavior CTX-02"
                )
                self.assertEqual(code, expected, output)
                self.assertIn(message, output)
        self.assertEqual(
            self.run_trace(entry(), "--module", "none=none/*", tests="CTX-02")[0], 2
        )

    def test_an_annotation_is_not_proof(self):
        code, output = self.run_trace(entry(), tests="none", code="@behavior CTX-02")
        self.assertEqual(code, 1)
        self.assertIn("no valid citation in: unit", output)

    def test_missing_proof_fails(self):
        code, output = self.run_trace(entry(), tests="it('answers')")
        self.assertEqual(code, 1)
        self.assertIn("CTX-02 has no valid citation in: unit", output)

    def test_missing_layer_fails(self):
        code, output = self.run_trace(entry(proof="unit, system"), tests="CTX-02")
        self.assertEqual(code, 1)
        self.assertIn("no valid citation in: system", output)

    def test_proof_in_another_layer_does_not_replace_the_declared_one(self):
        code, output = self.run_trace(entry(proof="system"), tests="CTX-02")
        self.assertEqual(code, 1)
        self.assertIn("no valid citation in: system", output)

    def test_source_mode_states_its_limit(self):
        self.assertIn("even in a comment", self.run_trace(entry(), tests="CTX-02")[1])

    def test_unknown_id_fails(self):
        code, output = self.run_trace(entry(), tests="CTX-02 CTX-99")
        self.assertEqual(code, 1)
        self.assertIn("CTX-99 is not in the catalog", output)

    def test_ordinary_test_names_are_not_citations(self):
        catalog = entry("CART-02")
        code, output = self.run_trace(catalog, tests="def test_cart_2_items_render")
        self.assertEqual(code, 1)
        self.assertIn("CART-02 has no valid citation", output)
        code, output = self.run_trace(
            catalog, tests="CART-02 test_cart_10_items_render"
        )
        self.assertEqual(code, 0, output)

    def test_another_id_is_not_this_one(self):
        for name in ("MINI-CTX-02 x", "WEB_CTX_02 x", "ctx-02 x"):
            with self.subTest(name):
                self.assertIn("1 without full", self.run_trace(entry(), tests=name)[1])

    def test_go_and_xctest_names(self):
        for name in ("func TestCTX_02_adds", "func testCTX_02", "Test_CTX_02"):
            with self.subTest(name):
                self.assertEqual(self.run_trace(entry(), tests=name)[0], 0)

    def test_prefix_and_revision_need_their_exact_form(self):
        for name in ("test_latest_ctx_02", "contestCTX_02"):
            with self.subTest(name):
                self.assertIn("1 without full", self.run_trace(entry(), tests=name)[1])
        self.assertEqual(self.run_trace(entry(), tests="TestCTX_02_R404Response")[0], 0)

    def test_digits_must_match(self):
        code, output = self.run_trace(entry(), tests="CTX-2: answers")
        self.assertEqual(code, 1)
        self.assertIn("CTX-2 is not in the catalog", output)

    def test_longer_number_is_not_a_prefix_match(self):
        code, output = self.run_trace(entry(), tests="CTX-021")
        self.assertEqual(code, 1)
        self.assertIn("CTX-021 is not in the catalog", output)

    def test_retired_id_fails(self):
        catalog = entry() + entry("CTX-03", status="retired, 2026-02-01: unused")
        code, output = self.run_trace(catalog, tests="CTX-02 CTX-03")
        self.assertEqual(code, 1)
        self.assertIn("CTX-03 is retired", output)

    def test_outdated_revision_fails_and_proves_nothing(self):
        code, output = self.run_trace(entry(revision="2"), tests="CTX-02")
        self.assertEqual(code, 1)
        self.assertIn("revision 1, but the catalog has revision 2", output)
        self.assertIn("1 without full test proof", output)

    def test_format_faults_fail(self):
        faults = {
            "defined twice": entry() + entry(),
            "needs a Source": entry().replace("- **Source:** Owner, 2026-01-01\n", ""),
            "needs a status": entry(status="done"),
            "whole-number revision": entry(revision="two"),
            "incomplete evidence": entry(proof="unit, manual:"),
            "write an entry heading": entry() + "## CTX-04 Wrong level\n",
        }
        for message, catalog in faults.items():
            with self.subTest(message):
                code, output = self.run_trace(catalog, tests="CTX-02")
                self.assertEqual(code, 1)
                self.assertIn(message, output)

    def test_skl_34_shared_report_cannot_prove_two_layers(self):
        report = "<testsuite><testcase name='CTX-02: answers'/></testsuite>"
        catalog = entry(proof="unit, system")
        code, output = self.run_trace(catalog, "--junit", "system=*.xml", junit=report)
        self.assertEqual(code, 2, output)
        self.assertIn("system and unit", output)
        Path("system.xml").write_text(report, encoding="utf-8")
        code, output = self.run_trace(
            catalog, "--junit", "system=system.xml", junit=report
        )
        self.assertEqual(code, 0, output)

    def test_only_passed_junit_tests_count(self):
        for child, expected in (
            ("", 0),
            ("<failure/>", 1),
            ("<skipped/>", 1),
            ("<error/>", 1),
        ):
            with self.subTest(child or "passed"):
                report = (
                    "<testsuites><testsuite>"
                    f"<testcase name='CTX-02: answers'>{child}</testcase>"
                    "</testsuite></testsuites>"
                )
                self.assertEqual(self.run_trace(entry(), junit=report)[0], expected)

    def test_other_evidence_is_listed(self):
        code, output = self.run_trace(
            entry() + entry("CTX-05", proof="manual: docs/release.md"), tests="CTX-02"
        )
        self.assertEqual(code, 0, output)
        self.assertIn("CTX-05 relies on evidence this script cannot check", output)

    def test_evidence_detail_can_hold_a_comma(self):
        proof = "unit, benchmark: `make bench`, p95 under 200 ms, system"
        code, output = self.run_trace(entry(proof=proof), tests="CTX-02")
        self.assertEqual(code, 1)
        self.assertIn("CTX-02 has no valid citation in: system\n", output)
        self.assertIn("`make bench`, p95 under 200 ms", output)

    def test_proposed_entries_need_no_test(self):
        catalog = entry() + entry("CTX-06", status="proposed")
        self.assertEqual(self.run_trace(catalog, tests="CTX-02")[0], 0)

    def test_max_unproven_is_a_ceiling(self):
        catalog = entry() + entry("CTX-07")
        for limit, expected in (("0", 1), ("1", 0)):
            with self.subTest(limit):
                code, _ = self.run_trace(
                    catalog, "--max-unproven", limit, tests="CTX-02"
                )
                self.assertEqual(code, expected)
        _, output = self.run_trace(catalog, "--max-unproven", "5", tests="CTX-02")
        self.assertIn("lower --max-unproven to 1", output)

    def test_examples_in_code_blocks_are_ignored(self):
        catalog = entry() + "```markdown\n" + entry() + "```\n"
        self.assertEqual(self.run_trace(catalog, tests="CTX-02")[0], 0)

    def test_wrapped_fields_are_joined(self):
        entries, _ = trace_behaviors.read_catalog(
            "### CTX-02 T\n- **Behavior:** When asked,\n  the app shall answer.\n"
        )
        self.assertEqual(
            entries["CTX-02"].fields["behavior"], "When asked, the app shall answer."
        )

    def test_bad_input_is_not_a_pass(self):
        self.assertEqual(self.run_trace("# Empty\n", tests="CTX-02")[0], 2)
        self.assertEqual(self.run_trace(entry(), junit="<broken")[0], 2)
        self.assertEqual(self.run_trace(entry(), "--tests", "unit=none/*.x")[0], 2)
        self.assertEqual(self.run_trace(entry())[0], 2)
        self.assertEqual(
            self.run_trace(entry(), "--require-code", tests="CTX-02")[0], 2
        )


if __name__ == "__main__":
    unittest.main()
