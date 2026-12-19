#!/usr/bin/env python3
"""Build clause-numbered Markdown of the current U.S. Constitution.

Reads the National Archives transcriptions saved in source/archives.gov/ and
writes:
  current/constitution.md  - Preamble + Articles I-VII, every clause numbered
  current/amendments.md    - Amendments I-XXVII, every clause numbered

Clause IDs (used throughout the convention to reference text):
  PRE        Preamble
  I.8.3      Article I, Section 8, Clause 3
  V.1        Article V, clause 1 (articles with no sections)
  A14.1      Amendment XIV, Section 1
  A17.2      Amendment XVII, paragraph 2 (amendments without sections)
  A1.1       Amendment I (single paragraph)

Usage: python3 scripts/build_current.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "archives.gov"
OUT = ROOT / "current"

ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7,
         "VIII": 8, "IX": 9, "X": 10}


def roman_to_int(s):
    vals = {"I": 1, "V": 5, "X": 10}
    total = 0
    for i, c in enumerate(s):
        v = vals[c]
        if i + 1 < len(s) and vals[s[i + 1]] > v:
            total -= v
        else:
            total += v
    return total


def html_to_lines(raw, link_marker=None):
    """Strip HTML to a list of non-empty text lines.

    If link_marker is given, anchors pointing at amendments are wrapped as
    ⟦text⟧{AMEND} so superseded/modified passages can be flagged.
    """
    m = re.search(r"<main.*?</main>", raw, re.S) or re.search(r"<body.*?</body>", raw, re.S)
    s = m.group(0)
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S)
    if link_marker:
        def repl(mo):
            amend = mo.group(1).upper()
            return "⟦" + mo.group(2) + "⟧{" + amend + "}"
        s = re.sub(r'<a [^>]*href="/founding-docs/amendments-11-27#toc-amendment-([ivx]+)"[^>]*>(.*?)</a>',
                   repl, s, flags=re.S)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</(p|h\d|div|li)>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in s.split("\n")]
    return [ln for ln in lines if ln]


# What each flagged passage in the 1787 text was changed by (per archives.gov notes).
AMEND_NOTES = {
    "XI": "Modified by Amendment XI (suits against States).",
    "XII": "Superseded by Amendment XII (separate ballots for President and Vice President).",
    "XIII": "Superseded by Amendment XIII (abolition of slavery).",
    "XIV": "Superseded by Amendment XIV, Section 2 (apportionment by whole number of persons).",
    "XVI": "Modified by Amendment XVI (income tax without apportionment).",
    "XVII": "Superseded by Amendment XVII (direct election of Senators).",
    "XX": "Superseded by Amendment XX, Section 2 (Congress meets January 3).",
    "XXV": "Affected by Amendment XXV (presidential succession and disability).",
}


SIGNER_STATES = {"Delaware", "Maryland", "Virginia", "North Carolina", "South Carolina",
                 "Georgia", "New Hampshire", "Massachusetts", "Connecticut", "New York",
                 "New Jersey", "Pennsylvania"}


def build_constitution():
    raw = (SRC / "constitution-transcript.html").read_text(encoding="utf-8")
    lines = html_to_lines(raw, link_marker=True)
    start = next(i for i, l in enumerate(lines) if l.startswith("We the People"))
    end = next(i for i, l in enumerate(lines) if l.startswith("Alexander Hamilton"))
    # Signers continue to Pennsylvania delegation; find the last signer line.
    tail = lines[end:]
    last = end + next(i for i, l in enumerate(tail) if l.startswith("Gouv Morris")) \
        if any(l.startswith("Gouv Morris") for l in tail) else end + 20
    body = lines[start:last + 1]

    out = []
    out.append("# The Constitution of the United States — Current Text (1787 body)\n")
    out.append("> Source: National Archives transcription of the engrossed parchment "
               "(<https://www.archives.gov/founding-docs/constitution-transcript>). "
               "Spelling, capitalization and punctuation follow the original.\n>\n"
               "> **Clause IDs** in brackets (e.g. `[I.8.3]`) are added for reference during the "
               "convention; they are not part of the text. "
               "Passages ~~struck through~~ with a ⚠️ note have since been superseded by amendment; "
               "<u>underlined</u> passages with a ⚠️ note were modified but remain partly in force. "
               "Both are kept verbatim here so nothing is lost by omission. "
               "Amendments are in [amendments.md](amendments.md).\n")

    art = None
    sec = None
    clause = 0
    footnotes = []
    in_sigs = False

    def render(text):
        def repl(mo):
            passage, amend = mo.group(1).strip(), mo.group(2)
            footnotes.append(amend)
            note = AMEND_NOTES[amend]
            if note.startswith("Superseded"):
                # Text no longer operative: strike it through but keep it verbatim.
                return f"~~{passage}~~ ⚠️ *[{note}]* "
            # Text still partly operative: flag it without striking.
            return f"<u>{passage}</u> ⚠️ *[{note}]* "
        return re.sub(r"⟦(.*?)⟧\{([IVX]+)\}", repl, text)

    for ln in body:
        m_art = re.match(r"^Article\. ([IVX]+)\.$", ln)
        m_sec = re.match(r"^Section\. (\d+)\.$", ln)
        if ln.startswith("We the People"):
            out.append("## Preamble\n")
            out.append(f"**[PRE]** {ln}\n")
        elif m_art:
            art = m_art.group(1)
            sec = None
            clause = 0
            out.append(f"## Article {art}\n")
        elif m_sec:
            sec = m_sec.group(1)
            clause = 0
            out.append(f"### Article {art}, Section {sec}\n")
        elif ln.startswith("The Word, \"the,\" being interlined"):
            out.append("## Closing Matter (not operative text)\n")
            out.append(f"*Scrivener's note:* {ln}\n")
        elif ln.startswith("Attest "):
            out.append(f"*{ln}*\n")
        elif ln.startswith("done in Convention"):
            out.append(f"{ln}\n")
            out.append("### Signers\n")
            in_sigs = True
        elif in_sigs:
            if ln in SIGNER_STATES:
                out.append(f"\n**{ln}**\n")
            else:
                out.append(f"- {ln}")
        else:
            clause += 1
            cid = f"{art}.{sec}.{clause}" if sec else f"{art}.{clause}"
            text = re.sub(r" {2,}", " ", re.sub(r" +([,.;])", r"\1", render(ln))).strip()
            out.append(f"**[{cid}]** {text}\n")
    out.append("")
    (OUT / "constitution.md").write_text("\n".join(out), encoding="utf-8")
    return footnotes


def build_amendments():
    bor = html_to_lines((SRC / "bill-of-rights-transcript.html").read_text(encoding="utf-8"))
    later = html_to_lines((SRC / "amendments-11-27.html").read_text(encoding="utf-8"))

    out = []
    out.append("# The Constitution of the United States — Amendments I–XXVII\n")
    out.append("> Sources: National Archives transcriptions "
               "(<https://www.archives.gov/founding-docs/bill-of-rights-transcript>, "
               "<https://www.archives.gov/founding-docs/amendments-11-27>). "
               "Amendments I–X ratified December 15, 1791.\n>\n"
               "> **Clause IDs**: `[A14.1]` = Amendment XIV, Section 1; for amendments without "
               "numbered sections, the number after the dot is the paragraph. "
               "Notes in *italics* come from the National Archives and record what each "
               "amendment changed.\n")

    # Bill of Rights: the second listing ("Amendment I" .. "Amendment X").
    i = next(i for i, l in enumerate(bor) if l == "Amendment I")
    while i < len(bor):
        m = re.match(r"^Amendment ([IVX]+)$", bor[i])
        if not m:
            break
        num = roman_to_int(m.group(1))
        out.append(f"## Amendment {m.group(1)}\n")
        out.append("*Passed by Congress September 25, 1789. Ratified December 15, 1791.*\n")
        out.append(f"**[A{num}.1]** {bor[i + 1]}\n")
        i += 2
        if num == 10:
            break

    # Amendments XI-XXVII.
    i = next(i for i, l in enumerate(later) if l == "AMENDMENT XI")
    stop = next(j for j, l in enumerate(later) if l.startswith("Back to Constitution Main Page"))
    num = None
    sec = None
    para = 0
    while i < stop:
        ln = later[i]
        m_am = re.match(r"^AMENDMENT ([IVX]+)$", ln)
        m_sec = re.match(r"^Section (\d+)\.$", ln)
        if m_am:
            num = roman_to_int(m_am.group(1))
            sec = None
            para = 0
            out.append(f"## Amendment {m_am.group(1)}\n")
        elif ln.startswith(("Passed by Congress", "Originally proposed")):
            out.append(f"*{ln}*\n")
        elif ln.startswith(("Note:", "*")):
            out.append(f"> *{ln}*\n")
        elif m_sec:
            sec = int(m_sec.group(1))
            para = 0
        else:
            # A sentence split across lines (e.g. Amendment XXIII §1 ends in ":") stays one clause.
            while ln.endswith(":") and i + 1 < stop and not re.match(r"^(AMENDMENT|Section) ", later[i + 1]):
                i += 1
                ln = ln + " " + later[i]
            if sec is not None:
                para += 1
                cid = f"A{num}.{sec}" if para == 1 else f"A{num}.{sec}.{para}"
            else:
                para += 1
                cid = f"A{num}.{para}"
            out.append(f"**[{cid}]** {ln}\n")
        i += 1
    out.append("")
    (OUT / "amendments.md").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    fns = build_constitution()
    build_amendments()
    print("constitution.md: flagged passages ->", fns)
    print("wrote", OUT / "constitution.md", "and", OUT / "amendments.md")
