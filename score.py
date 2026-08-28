#!/usr/bin/env python3
"""Score a PR description for AI-generated writing. Stdlib only.

Usage: python score.py < pr_body.txt
Exit: prints a markdown report to stdout.
"""

import json
import re
import sys

# Dead giveaways: explicit agent signatures. Any hit = certain.
SIGNATURES = [
    r"generated with \[?claude code",
    r"🤖 generated with",
    r"co-authored-by: claude",
    r"co-authored-by: .*\[bot\]",
    r"created by \[?(cursor|devin|copilot|codex|aider)",
    r"\bthis pr was (written|created|generated) by (an )?ai\b",
]

# The load-bearing cluster: words ~0.7% of PRs used in early 2025, ~37% by mid-2026
# (louisabraham.github.io/load-bearing). Weighted 1 each.
LOAD_BEARING = [
    "load-bearing",
    "plainly",
    "quietly",
    "refusal",
    "survived",
    "re-derived",
    "halves",
    "asserted",
    "nobody",
    "genuinely",
    "deliberately",
    "premise",
    "refuses",
    "pre-fix",
    "outright",
    "comprehensive",
    "seamlessly",
    "robust",
    "leverage",
    "leverages",
    "streamline",
    "streamlines",
    "delve",
    "crucial",
    "pivotal",
    "holistic",
    "meticulously",
    "furthermore",
    "additionally",
]

# Structural tells, weight 2 each.
STRUCTURE = [
    (r"^#+\s*(summary|changes|test plan|testing)\s*$", "boilerplate section headers"),
    (r"^\s*[-*]\s+\*\*[^*]+\*\*[::]", "bold-lead bullet lists"),
    (r"^\s*\|.*\|.*\|\s*$", "markdown tables"),
]


def score(body: str) -> dict:
    low = body.lower()
    words = re.findall(r"[a-z][a-z\-_]*", low)
    n = max(len(words), 1)

    for pat in SIGNATURES:
        if re.search(pat, low):
            return {
                "verdict": "AI (signed)",
                "score": 100,
                "evidence": [f"explicit signature: `{pat}`"],
            }

    evidence, pts = [], 0.0

    hits = [w for w in LOAD_BEARING if w in words]
    if hits:
        # ponytail: linear points per hit, naive but monotone; tune weights when we have labels
        pts += min(len(hits) * 8, 40)
        evidence.append(f"load-bearing vocabulary: {', '.join(sorted(set(hits))[:8])}")

    emdash = body.count("\u2014") / n * 10_000
    if emdash > 20:  # human baseline ~0.2 per 10k words; agents ~123
        pts += 25
        evidence.append(f"em-dash rate {emdash:.0f}/10k words (human baseline ≈0.2)")

    for pat, name in STRUCTURE:
        if re.search(pat, body, re.MULTILINE | re.IGNORECASE):
            pts += 10
            evidence.append(name)

    pts = min(round(pts), 95)  # never certain without a signature
    verdict = (
        "likely AI" if pts >= 50 else "possibly AI" if pts >= 25 else "likely human"
    )
    return {"verdict": verdict, "score": pts, "evidence": evidence}


if __name__ == "__main__":
    body = sys.stdin.read()
    r = score(body)
    lines = [f"**AI-generation score: {r['score']}/100 — {r['verdict']}**", ""]
    lines += [f"- {e}" for e in r["evidence"]] or ["- no signals found"]
    lines += [
        "",
        "_Heuristic, not proof. Based on [load-bearing](https://louisabraham.github.io/load-bearing/)._",
    ]
    print("\n".join(lines))
    # machine-readable line for the workflow
    print("\n<!--" + json.dumps(r) + "-->")
