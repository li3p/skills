#!/usr/bin/env python3
"""Offline tests for search_standards.py."""

from __future__ import annotations

import importlib.util
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit


MODULE_PATH = Path(__file__).with_name("search_standards.py")
SPEC = importlib.util.spec_from_file_location("search_standards", MODULE_PATH)
assert SPEC and SPEC.loader
SEARCH = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = SEARCH
SPEC.loader.exec_module(SEARCH)


class FakeResponse:
    def __init__(self, payload: object) -> None:
        self.body = json.dumps(payload).encode("utf-8")

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args: object) -> None:
        return None

    def read(self) -> bytes:
        return self.body


class SearchStandardsTests(unittest.TestCase):
    response_payload = [
        {
            "caseIdentifierUUID": "6b9bf846-d7cc-11e8-824f-0242ac160002",
            "statementCode": "3.NF.A.1",
            "description": "Understand a fraction as equal parts of a whole.",
            "jurisdiction": "Multi-State",
            "score": 0.91,
        }
    ]

    def setUp(self) -> None:
        self.last_request = None

    def fake_urlopen(self, request: object, timeout: float) -> FakeResponse:
        self.last_request = request
        self.assertEqual(timeout, 20.0)
        return FakeResponse(self.response_payload)

    def run_main(self, argv: list[str], *, key: str = "test-key") -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with mock.patch.object(SEARCH, "urlopen", side_effect=self.fake_urlopen):
            result = SEARCH.main(
                argv,
                environ={
                    "LEARNING_COMMONS_API_KEY": key,
                    "LEARNING_COMMONS_BASE_URL": "https://example.test/knowledge-graph/v0",
                },
                stdout=stdout,
                stderr=stderr,
            )
        return result, stdout.getvalue(), stderr.getvalue()

    def test_semantic_search_builds_filters_and_json(self) -> None:
        result, stdout, stderr = self.run_main(
            [
                "--query",
                "equal parts",
                "--subject",
                "Mathematics",
                "--grade",
                "3",
                "--format",
                "json",
            ]
        )
        self.assertEqual(result, 0)
        self.assertEqual(stderr, "")
        output = json.loads(stdout)
        self.assertEqual(output["results"][0]["statementCode"], "3.NF.A.1")
        self.assertIsNotNone(self.last_request)
        params = parse_qs(urlsplit(self.last_request.full_url).query)
        self.assertEqual(params["query"], ["equal parts"])
        self.assertEqual(params["gradeLevel"], ["3"])
        self.assertEqual(params["academicSubject"], ["Mathematics"])
        self.assertEqual(params["normalizedStatementType"], ["Standard"])
        self.assertEqual(params["jurisdiction"], ["Multi-State"])
        headers = {key.lower(): value for key, value in self.last_request.header_items()}
        self.assertEqual(headers["x-api-key"], "test-key")

    def test_exact_code_outputs_codes_only(self) -> None:
        result, stdout, stderr = self.run_main(
            ["--statement-code", "3.NF.A.1", "--format", "codes"]
        )
        self.assertEqual(result, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(stdout.strip(), "3.NF.A.1")
        params = parse_qs(urlsplit(self.last_request.full_url).query)
        self.assertEqual(params["statementCode"], ["3.NF.A.1"])
        self.assertNotIn("query", params)
        self.assertNotIn("normalizedStatementType", params)

    def test_missing_key_is_actionable_and_does_not_make_request(self) -> None:
        stderr = io.StringIO()
        with mock.patch.object(SEARCH, "urlopen") as opener:
            result = SEARCH.main(
                ["--query", "fractions"],
                environ={},
                stdout=io.StringIO(),
                stderr=stderr,
            )
        self.assertEqual(result, 2)
        self.assertIn("LEARNING_COMMONS_API_KEY is not set", stderr.getvalue())
        opener.assert_not_called()

    def test_authentication_error_does_not_echo_key(self) -> None:
        failure = HTTPError(
            "https://example.test",
            401,
            "Unauthorized",
            {},
            io.BytesIO(b'{"message":"No API key found in request"}'),
        )
        with mock.patch.object(SEARCH, "urlopen", side_effect=failure):
            stderr = io.StringIO()
            result = SEARCH.main(
                ["--query", "fractions"],
                environ={
                    "LEARNING_COMMONS_API_KEY": "secret-test-key",
                    "LEARNING_COMMONS_BASE_URL": "https://example.test",
                },
                stdout=io.StringIO(),
                stderr=stderr,
            )
        self.assertEqual(result, 3)
        self.assertIn("authentication failed", stderr.getvalue())
        self.assertNotIn("secret-test-key", stderr.getvalue())

    def test_markdown_escapes_table_content(self) -> None:
        rendered = SEARCH.render_markdown(
            [
                {
                    "statementCode": "X.1",
                    "jurisdiction": "Multi-State",
                    "score": 1.0,
                    "description": "Compare A | B\ncarefully.",
                }
            ]
        )
        self.assertIn("Compare A \\| B carefully.", rendered)


if __name__ == "__main__":
    unittest.main()
