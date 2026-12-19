#!/usr/bin/env python3
"""Create the Phase 2 review worksheets from current/*.md.

Writes one file per article into review/, plus one for the Preamble and one
for the amendments. Each clause gets a block with its current text and empty
fields for the convention's decision, proposed text and reasoning.

The worksheets are meant to be edited by hand, so this script will not
overwrite an existing file. Pass --force to regenerate (this discards edits).

Usage: python3 scripts/build_review.py [--force]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUR = ROOT / "current"
OUT = ROOT / "review"

CLAUSE = re.compile(r"^\*\*\[([^\]]+)\]\*\* (.*)$")

ARTICLE_TITLES = {
    "I": "The Legislative Branch",
    "II": "The Executive Branch",
    "III": "The Judicial Branch",
    "IV": "The States",
    "V": "Amending the Constitution",
    "VI": "Debts, Supremacy, Oaths",
    "VII": "Ratification",
}

# Amendments that change each article; listed in that article's worksheet so
# the folding-in is decided alongside the clause it touches.
RELATED_AMENDMENTS = {
    "I": "A14.2 (apportionment), A16 (income tax), A17 (election of Senators), "
         "A20.2 (meeting date), A27 (congressional pay)",
    "II": "A12 (Electoral College), A20 (terms, President elect), A22 (term limits), "
          "A23 (D.C. electors), A25 (succession and disability)",
    "III": "A11 (suits against States); A5–A8 (criminal and civil trial rights)",
    "IV": "A13 (slavery), A14.1 (citizenship, due process, equal protection)",
    "V": "None directly. Decide here how the new document can be amended.",
    "VI": "A14.3 and A14.4 (oath-breakers barred from office; public debt)",
    "VII": "None. Decide here how the new document takes effect.",
}

BLOCK = """### [{cid}]

> {text}
{flag}
- **Decision:** _pending_ <!-- Keep / Change / Remove / Move -->
- **Proposed text:**
- **Reasoning:**
"""

AMEND_BLOCK = """### [{cid}]

> {text}

- **Decision:** _pending_ <!-- Fold in / Fold in with changes / Remove / Keep separate -->
- **Goes to:** <!-- clause ID in the new body, e.g. I.3.1 -->
- **Proposed text:**
- **Reasoning:**
"""

HOW_TO = """\
**How to use this worksheet.** Under each clause, fill in:

- **Decision**: one of **Keep**, **Change**, **Remove** or **Move**.
- **Proposed text**: for Change or Move only, the new wording. Strike and add words
  inline if that helps: `~~old words~~ **new words**`.
- **Reasoning**: why. Short is fine, but every decision gets one, Keep included.

New clauses go under **Additions** at the end, with an ID like `I.2.+1`.
"""


def parse(path):
    """Yield ('heading', text) and ('clause', cid, text) items from a current/ file."""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Closing Matter"):
            return
        m = CLAUSE.match(line)
        if m:
            yield ("clause", m.group(1), m.group(2))
        elif line.startswith("## ") or line.startswith("### "):
            yield ("heading", line)
        elif (line.startswith("> *") and not line.startswith("> **")) or line.startswith("*Passed") or line.startswith("*Originally"):
            yield ("note", line)


def flag_for(text):
    """Return a status line for clauses that carry superseded or modified text."""
    notes = re.findall(r"⚠️ \*\[(.*?)\]\*", text)
    if not notes:
        return ""
    return "\n" + "\n".join(f"- **Status:** {n}" for n in notes) + "\n"


def write(path, content, force):
    if path.exists() and not force:
        print(f"skip {path.relative_to(ROOT)} (exists; use --force to overwrite)")
        return
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def build_articles(force):
    items = list(parse(CUR / "constitution.md"))
    groups = {}  # key -> list of rendered lines
    order = []
    key = None
    for item in items:
        if item[0] == "heading":
            h = item[1]
            if h == "## Preamble":
                key = "PRE"
            elif h.startswith("## Article "):
                key = h.split()[-1]
            else:  # section heading
                groups[key].append(h.replace("### Article ", "## Article ") + "\n")
                continue
            if key not in groups:
                groups[key] = []
                order.append(key)
        elif item[0] == "clause":
            _, cid, text = item
            groups[key].append(BLOCK.format(cid=cid, text=text, flag=flag_for(text)))

    for n, key in enumerate(order):
        if key == "PRE":
            name, title = "00-preamble.md", "Preamble"
            related = ""
        else:
            name = f"{n:02d}-article-{key.lower()}.md"
            title = f"Article {key}: {ARTICLE_TITLES[key]}"
            related = f"**Related amendments:** {RELATED_AMENDMENTS[key]}\n\n"
        add_id = "PRE.+1" if key == "PRE" else f"{key}.+1"
        content = (f"# Review: {title}\n\n{HOW_TO}\n{related}"
                   f"Current text: [`current/constitution.md`](../current/constitution.md)\n\n"
                   + "\n".join(groups[key])
                   + f"\n## Additions\n\n<!-- Copy this block for each new clause.\n\n"
                   f"### [{add_id}] (new)\n\n- **Proposed text:**\n- **Goes after:**\n"
                   f"- **Reasoning:**\n-->\n")
        write(OUT / name, content, force)


def build_amendments(force):
    out = ["# Review: Amendments I–XXVII\n",
           "The goal is a final document with **no amendments**. Each amendment is either "
           "folded into the main body or removed.\n",
           "- **Decision**: **Fold in** (as is), **Fold in with changes**, **Remove** "
           "(spent or repealed) or **Keep separate** (needs a reason).",
           "- **Goes to**: the clause ID in the new body where the text lands. When it "
           "replaces an existing clause, use that clause's ID and note it in that "
           "article's worksheet too.",
           "- **Proposed text** and **Reasoning**: as in the article worksheets.\n",
           "Current text: [`current/amendments.md`](../current/amendments.md)\n"]
    for item in parse(CUR / "amendments.md"):
        if item[0] == "heading" and item[1].startswith("## Amendment"):
            out.append(item[1] + "\n")
        elif item[0] == "note":
            out.append(item[1] + "\n")
        elif item[0] == "clause":
            out.append(AMEND_BLOCK.format(cid=item[1], text=item[2]))
    write(OUT / "08-amendments.md", "\n".join(out), force)


if __name__ == "__main__":
    force = "--force" in sys.argv
    OUT.mkdir(exist_ok=True)
    build_articles(force)
    build_amendments(force)
