#!/usr/bin/env python3
"""Search Learning Commons academic standards without exposing API credentials."""

from __future__ import annotations

import argparse
import json
import os
import socket
import sys
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence, TextIO
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "https://api.learningcommons.org/knowledge-graph/v0"
DEFAULT_API_KEY_ENV = "LEARNING_COMMONS_API_KEY"
SUBJECTS = (
    "English Language Arts",
    "Mathematics",
    "Science",
    "Social Studies",
    "Other",
)
GRADES = ("PK", "K", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12")
STATEMENT_TYPES = ("Standard", "Standard Grouping", "Other")


@dataclass
class LookupError(Exception):
    message: str
    exit_code: int = 1

    def __str__(self) -> str:
        return self.message


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Search authoritative U.S. K-12 academic standards in the "
            "Learning Commons Knowledge Graph."
        )
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--query",
        help="Free-text semantic query against official standard descriptions.",
    )
    mode.add_argument(
        "--statement-code",
        help="Case-insensitive exact statement code, for example 3.NF.A.1.",
    )
    parser.add_argument(
        "--grade",
        action="append",
        choices=GRADES,
        dest="grades",
        help="Grade filter. Repeat for multiple grades.",
    )
    parser.add_argument("--subject", choices=SUBJECTS, help="Academic subject filter.")
    parser.add_argument(
        "--jurisdiction",
        default="Multi-State",
        help='U.S. state/territory or "Multi-State" (default: Multi-State).',
    )
    parser.add_argument(
        "--statement-type",
        choices=(*STATEMENT_TYPES, "any"),
        help=(
            'Normalized statement type. Semantic search defaults to "Standard"; '
            'exact-code lookup defaults to "any".'
        ),
    )
    parser.add_argument("--limit", type=int, default=5, help="Result limit from 1 to 50.")
    parser.add_argument(
        "--format",
        choices=("json", "markdown", "codes"),
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--api-key-env",
        default=DEFAULT_API_KEY_ENV,
        help=f"Environment variable containing the API key (default: {DEFAULT_API_KEY_ENV}).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="HTTP timeout in seconds (default: 20).",
    )
    return parser


def validate_args(args: argparse.Namespace) -> None:
    if args.query is not None:
        args.query = args.query.strip()
        if not args.query:
            raise LookupError("--query cannot be blank.", 2)
        if len(args.query) > 500:
            raise LookupError("--query must be at most 500 characters.", 2)
    if args.statement_code is not None:
        args.statement_code = args.statement_code.strip()
        if not args.statement_code:
            raise LookupError("--statement-code cannot be blank.", 2)
        if len(args.statement_code) > 50:
            raise LookupError("--statement-code must be at most 50 characters.", 2)
    if not 1 <= args.limit <= 50:
        raise LookupError("--limit must be between 1 and 50.", 2)
    if not 1 <= args.timeout <= 120:
        raise LookupError("--timeout must be between 1 and 120 seconds.", 2)
    if not args.jurisdiction.strip():
        raise LookupError("--jurisdiction cannot be blank.", 2)


def build_params(args: argparse.Namespace) -> list[tuple[str, str]]:
    params: list[tuple[str, str]] = []
    if args.query is not None:
        params.append(("query", args.query))
    else:
        params.append(("statementCode", args.statement_code))
    for grade in args.grades or []:
        params.append(("gradeLevel", grade))
    if args.subject:
        params.append(("academicSubject", args.subject))
    statement_type = args.statement_type
    if statement_type is None and args.query is not None:
        statement_type = "Standard"
    if statement_type not in {None, "any"}:
        params.append(("normalizedStatementType", statement_type))
    params.append(("jurisdiction", args.jurisdiction.strip()))
    params.append(("limit", str(args.limit)))
    return params


def validate_base_url(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    parts = urlsplit(normalized)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise LookupError("LEARNING_COMMONS_BASE_URL must be an absolute HTTP(S) URL.", 2)
    return normalized


def extract_error_message(body: bytes, fallback: str) -> str:
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return fallback
    if isinstance(payload, dict):
        for key in ("message", "error", "detail"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
    return fallback


def request_results(
    *,
    base_url: str,
    api_key: str,
    params: Sequence[tuple[str, str]],
    timeout: float,
) -> list[dict[str, Any]]:
    endpoint = f"{validate_base_url(base_url)}/academic-standards/search"
    request = Request(
        f"{endpoint}?{urlencode(params, doseq=True)}",
        headers={
            "Accept": "application/json",
            "User-Agent": "find-k12-standards/1.0",
            "x-api-key": api_key,
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read()
    except HTTPError as exc:
        body = exc.read()
        detail = extract_error_message(body, exc.reason or f"HTTP {exc.code}")
        if exc.code in {401, 403}:
            raise LookupError(
                "Learning Commons authentication failed. Check the API key stored in "
                "the configured environment variable.",
                3,
            ) from exc
        if exc.code == 422:
            raise LookupError(f"Learning Commons rejected a filter value: {detail}", 4) from exc
        if exc.code == 429:
            raise LookupError("Learning Commons rate limit reached. Retry later.", 5) from exc
        raise LookupError(f"Learning Commons API returned HTTP {exc.code}: {detail}", 5) from exc
    except (URLError, socket.timeout, TimeoutError) as exc:
        reason = getattr(exc, "reason", exc)
        raise LookupError(f"Could not reach Learning Commons: {reason}", 5) from exc

    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LookupError("Learning Commons returned an invalid JSON response.", 5) from exc

    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict) and isinstance(payload.get("data"), list):
        items = payload["data"]
    else:
        raise LookupError("Learning Commons returned an unexpected response shape.", 5)

    return deduplicate_results(item for item in items if isinstance(item, dict))


def deduplicate_results(items: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for item in items:
        key = (
            item.get("caseIdentifierUUID"),
            item.get("statementCode"),
            item.get("jurisdiction"),
        )
        if key in seen:
            continue
        seen.add(key)
        results.append(item)
    return results


def request_summary(params: Sequence[tuple[str, str]]) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for key, value in params:
        if key == "gradeLevel":
            summary.setdefault(key, []).append(value)
        else:
            summary[key] = value
    return summary


def render_json(results: Sequence[Mapping[str, Any]], params: Sequence[tuple[str, str]]) -> str:
    document = {
        "source": "Learning Commons Knowledge Graph",
        "request": request_summary(params),
        "count": len(results),
        "results": list(results),
    }
    return json.dumps(document, ensure_ascii=False, indent=2)


def markdown_cell(value: Any) -> str:
    if value is None or value == "":
        return "—"
    return str(value).replace("\n", " ").replace("|", "\\|").strip()


def render_markdown(results: Sequence[Mapping[str, Any]]) -> str:
    lines = [
        "| Code | Jurisdiction | Score | Official statement |",
        "|---|---|---:|---|",
    ]
    for item in results:
        score = item.get("score")
        score_text = f"{score:.3f}" if isinstance(score, (int, float)) else "—"
        lines.append(
            "| "
            + " | ".join(
                (
                    markdown_cell(item.get("statementCode")),
                    markdown_cell(item.get("jurisdiction")),
                    score_text,
                    markdown_cell(item.get("description")),
                )
            )
            + " |"
        )
    if not results:
        lines.append("| — | — | — | No standards found |")
    return "\n".join(lines)


def render_codes(results: Sequence[Mapping[str, Any]]) -> str:
    return "\n".join(
        str(code)
        for item in results
        if (code := item.get("statementCode")) is not None and str(code).strip()
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    environ: Mapping[str, str] | None = None,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        validate_args(args)
        env = os.environ if environ is None else environ
        api_key = env.get(args.api_key_env, "").strip()
        if not api_key:
            raise LookupError(
                f"{args.api_key_env} is not set. Create an API key in the Learning Commons "
                "Platform and store it in that environment variable; do not paste it into chat.",
                2,
            )
        base_url = env.get("LEARNING_COMMONS_BASE_URL", DEFAULT_BASE_URL)
        params = build_params(args)
        results = request_results(
            base_url=base_url,
            api_key=api_key,
            params=params,
            timeout=args.timeout,
        )
        if args.format == "markdown":
            output = render_markdown(results)
        elif args.format == "codes":
            output = render_codes(results)
        else:
            output = render_json(results, params)
        if output:
            print(output, file=stdout)
        return 0
    except LookupError as exc:
        print(f"error: {exc}", file=stderr)
        return exc.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
