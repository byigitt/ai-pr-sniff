#!/usr/bin/env python3
"""Smallest check that fails if the scorer breaks."""
from score import score

ai = """## Summary
This PR deliberately refactors the auth module — genuinely a comprehensive,
robust improvement that quietly leverages the existing premise.

## Test plan
- **Unit tests**: added — all pass

🤖 Generated with [Claude Code](https://claude.ai/code)
"""

human = "fix typo in readme"

r_ai, r_human = score(ai), score(human)
assert r_ai["score"] == 100 and "signed" in r_ai["verdict"], r_ai
assert r_human["score"] < 25 and r_human["verdict"] == "likely human", r_human

unsigned = ai.replace("🤖 Generated with [Claude Code](https://claude.ai/code)", "")
r = score(unsigned)
assert 25 <= r["score"] < 100, r
print("ok:", r_ai["verdict"], "/", r["verdict"], f"({r['score']})", "/", r_human["verdict"])
