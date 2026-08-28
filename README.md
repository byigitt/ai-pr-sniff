# ai-pr-sniff

Heuristic detector for AI-generated pull request descriptions, as a GitHub Action.

Inspired by [The load-bearing vocabulary of Claude](https://louisabraham.github.io/load-bearing/):
a cluster of PR vocabulary that was 0.7% of GitHub PRs in early 2025 and ~37% by mid-2026.

## What it checks

| Signal | Weight |
| --- | --- |
| Explicit agent signature (`🤖 Generated with Claude Code`, `Co-authored-by: Claude`, ...) | 100 (certain) |
| Load-bearing vocabulary (`plainly`, `genuinely`, `deliberately`, `comprehensive`, ...) | 8/word, max 40 |
| Em-dash rate above 20 per 10k words (human baseline ≈ 0.2) | 25 |
| Boilerplate structure (`## Summary` / `## Test plan` headers, bold-lead bullets, tables) | 10 each |

Verdicts: `likely human` (<25), `possibly AI` (25–49), `likely AI` (≥50), `AI (signed)` (signature found).

**This is a heuristic, not proof.** Humans imitate the style; agents can be told to avoid it.
Use it as a conversation starter, not a gate.

## Use in your repo

Add one workflow file — the action comments the score on every opened or
edited PR. No dependencies, Python stdlib only.

```yaml
name: AI PR sniff
on:
  pull_request:
    types: [opened, edited]
permissions:
  pull-requests: write
jobs:
  sniff:
    runs-on: ubuntu-latest
    steps:
      - uses: byigitt/ai-pr-sniff@v1
```

Or run locally:

```bash
python3 score.py < pr_body.txt
```

## Test

```bash
python3 test_score.py
```
