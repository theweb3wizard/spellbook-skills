#!/usr/bin/env python3
"""Convert Slither JSON output into a Markdown triage worksheet.

This utility never decides whether a finding is true/false and never runs Slither.
It preserves tool metadata and marks all imported findings UNVERIFIED.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _source_location(element: Any) -> str:
    element = _as_dict(element)
    mapping = _as_dict(element.get("source_mapping"))
    filename = mapping.get("filename_relative") or mapping.get("filename_short") or mapping.get("filename_absolute")
    lines = mapping.get("lines")
    location = ""
    if isinstance(filename, str) and filename:
        location = filename
    if isinstance(lines, list) and lines:
        valid_lines = [str(n) for n in lines if isinstance(n, int) and not isinstance(n, bool) and n > 0]
        if valid_lines:
            location += ":" + ",".join(valid_lines)
    kind = element.get("type")
    name = element.get("name")
    symbol = " / ".join(str(v) for v in (kind, name) if isinstance(v, str) and v)
    if symbol:
        location = f"{location} ({symbol})" if location else symbol
    return location or "Source location not supplied by Slither"


def parse_findings(payload: Any) -> list[dict[str, Any]]:
    if not isinstance(payload, dict):
        raise ValueError("top-level JSON value must be an object")
    if payload.get("success") is False:
        raise ValueError(f"Slither reported failure: {payload.get('error') or 'unspecified error'}")

    results = payload.get("results", {})
    if isinstance(results, dict) and "detectors" in results:
        raw = results["detectors"]
    elif isinstance(results, list):
        # Accommodate older/alternate Slither JSON layouts without guessing on object keys.
        raw = results
    elif "detectors" in payload:
        raw = payload["detectors"]
    else:
        raise ValueError("no recognized detector array found; expected results.detectors or detectors; refusing to infer zero findings")
    if raw is None:
        raise ValueError("detector array is null; refusing to infer zero findings")
    if not isinstance(raw, list):
        raise ValueError("expected results.detectors to be an array")

    findings: list[dict[str, Any]] = []
    for index, finding in enumerate(raw, start=1):
        if not isinstance(finding, dict):
            # Do not discard malformed entries silently.
            findings.append({
                "id": f"F-{index:03d}",
                "check": "Malformed finding object",
                "impact": "unknown",
                "confidence": "unknown",
                "description": f"A detector entry at index {index - 1} was not an object.",
                "locations": ["Unavailable"],
                "status": "UNVERIFIED",
            })
            continue
        elements = finding.get("elements", [])
        if not isinstance(elements, list):
            elements = []
        locations = [_source_location(item) for item in elements] or ["Source location not supplied by Slither"]
        description = finding.get("description")
        findings.append({
            "id": f"F-{index:03d}",
            "check": str(finding.get("check") or "unknown detector"),
            "impact": str(finding.get("impact") or "unknown"),
            "confidence": str(finding.get("confidence") or "unknown"),
            "description": str(description or "No description provided by the analyzer."),
            "locations": locations,
            "status": "UNVERIFIED",
        })
    return findings


def _inline_text(value: Any) -> str:
    """Escape untrusted analyzer text before placing it in Markdown inline contexts."""
    text = " ".join(str(value).splitlines())
    for character in ("\\", "`", "*", "_", "[", "]", "|", "<", ">", "#"):
        text = text.replace(character, "\\" + character)
    return text


def _safe_code_fence(text: str) -> str:
    """Return a Markdown fence longer than any backtick run in untrusted text."""
    runs = [len(match.group(0)) for match in re.finditer(r"`+", text)]
    return "`" * max(3, (max(runs) + 1) if runs else 3)


def markdown_report(findings: list[dict[str, Any]], source_name: str) -> str:
    lines = [
        "# Slither Finding Triage Worksheet",
        "",
        f"- **Input file:** `{_inline_text(source_name)}`",
        "- **Analyzer version / source commit:** Not embedded by this converter; record these manually before relying on the report.",
        f"- **Imported findings:** {len(findings)}",
        "- **Verification status:** Imported findings are unverified; this converter does not establish true/false positives.",
        "- **Tool scope:** This report reflects the supplied JSON only. It does not prove analysis completeness or contract security.",
        "",
    ]
    if not findings:
        lines.extend([
            "## No detector findings were parsed",
            "",
            "This is not proof that the code is secure. Confirm that compilation and analysis succeeded, check the JSON provenance, and record tool/configuration limitations.",
            "",
        ])
        return "\n".join(lines)

    for item in findings:
        lines.extend([
            f"## {item['id']} — {_inline_text(item['check'])}",
            "",
            f"- **Status:** {item['status']}",
            f"- **Reported impact:** {_inline_text(item['impact'])}",
            f"- **Reported confidence:** {_inline_text(item['confidence'])}",
            "- **Source locations:**",
        ])
        lines.extend([f"  - `{_inline_text(location)}`" for location in item["locations"]])
        lines.extend([
            "- **Original analyzer description (escaped code block):**",
            "",
            _safe_code_fence(item["description"]) + "text",
            item["description"],
            _safe_code_fence(item["description"]),
            "",
            "### Verification checklist",
            "- [ ] Confirm source commit and analyzer/tool versions.",
            "- [ ] Inspect the full code path, callers, modifiers and protections.",
            "- [ ] Establish attacker-controlled input and required preconditions.",
            "- [ ] Record supporting and refuting evidence.",
            "- [ ] Attempt a focused test/reproduction where feasible.",
            "- [ ] Record verification status and remaining uncertainty.",
            "- [ ] Document remediation and regression coverage if confirmed.",
            "",
        ])
    lines.extend([
        "## Overall limitations",
        "",
        "Do not infer that the contract is secure from this report. Findings may be false positives, false negatives, incomplete, stale, or based on a failed/incomplete build. A non-reproduction is not proof that a finding is false. For high-risk contracts, obtain appropriate independent security review.",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Slither JSON output file")
    parser.add_argument("--format", choices=("md", "json"), default="md", help="output format (default: md)")
    parser.add_argument("--output", type=Path, help="write to this file instead of stdout")
    args = parser.parse_args(argv)
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        findings = parse_findings(payload)
    except OSError as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        rendered = json.dumps({
            "sourceFile": args.input.name,
            "importedFindings": len(findings),
            "verificationStatus": "UNVERIFIED",
            "findings": findings,
            "securityConclusion": "No security conclusion is made by this converter.",
        }, indent=2, ensure_ascii=False) + "\n"
    else:
        rendered = markdown_report(findings, args.input.name)

    try:
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
    except OSError as exc:
        print(f"ERROR: cannot write output: {exc}", file=sys.stderr)
        return 2
    print(f"Parsed {len(findings)} finding(s); all remain UNVERIFIED.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
