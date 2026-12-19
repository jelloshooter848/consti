# Mock Constitutional Convention

A working rewrite of the U.S. Constitution. We are **not** starting from a blank page:
we start from the full current text and go through it line by line, so nothing is lost
just because nobody thought to bring it up.

## Goals

1. **Start from the real text.** Document the Constitution as it is today, including all
   27 amendments.
2. **Review every clause.** Each clause gets one decision: keep, change, remove, or move.
   New clauses are proposed as additions. Every decision stays visible, with its reasoning.
3. **Update the systems** where they need it, not only the wording.
4. **Fold the amendments in.** The finished document puts every amendment's effect into
   the main body and drops superseded and spent text. It starts fresh with **zero
   amendments**.
5. **Write a clean copy** once the review is done.
6. **Explain and defend it.** After the draft is complete, write a series of essays in the
   spirit of the Federalist Papers that explain the new text and argue for each change. The
   series opens with the case for keeping the existing framework, because the current
   Constitution is fundamentally sound. See [`essays/`](essays/README.md).

## Phases

| Phase | Folder | Status |
|---|---|---|
| 1. Current text, clause-numbered | [`current/`](current/) | ✅ Done |
| 1b. Ideas: proposals, open questions, conflicts | [`ideas/`](ideas/README.md) | 🟡 Started |
| 2. Line-by-line review (redline: removals, changes, additions, with reasons) | [`review/`](review/) | 🟡 Worksheets ready |
| 3. Clean consolidated draft, no amendments | `draft/` | — |
| 4. Explanatory essays, Federalist-style | [`essays/`](essays/README.md) | — (planned; begins after the draft) |

## Reference library

[`reference/`](reference/README.md) holds about 250 founding-era documents for checking what a
clause was meant to do before we change it:

- **Precursors:** Magna Carta, English Bill of Rights, Virginia Declaration of Rights and others
- **Independence:** Declaration of Independence and the resolutions that led to it
- **Confederation:** Articles of Confederation, Northwest Ordinance, the call for the convention
- **State constitutions, 1776–1786**
- **Federal Convention:** the Virginia, New Jersey, Pinckney and Hamilton plans, Madison's notes for
  all 88 days, other delegates' notes, the Committee of Style draft
- **Ratification:** all 85 Federalist Papers, an Anti-Federalist selection (Brutus, Federal
  Farmer, Mason, the Pennsylvania minority and others), all 13 State ratifications
- **Bill of Rights:** the twelve amendments Congress proposed in 1789
- **Modern commentary:** present-day reform arguments (sortition, House size, voting methods, gerrymandering, a current policy agenda, a plural executive, and the presidency, Congress and court options rejected in 1787), with fact-check notes

Where it helps, a document's header names the clauses it bears on, using the IDs below.

## Clause IDs

Every clause has a stable ID, so review notes can cite exactly what they change:

| ID | Meaning |
|---|---|
| `PRE` | Preamble |
| `I.8.3` | Article I, Section 8, Clause 3 (the Commerce Clause) |
| `V.1` | Article V, first paragraph (articles with no sections) |
| `A14.1` | Amendment XIV, Section 1 |
| `A17.2` | Amendment XVII, second paragraph (amendments with no sections) |
| `A25.4.2` | Amendment XXV, Section 4, second paragraph |

The numbers for the 1787 body follow the standard legal citation scheme.

## Current text (Phase 1)

- [`current/constitution.md`](current/constitution.md): Preamble and Articles I–VII,
  with signers. Passages that amendments made obsolete are kept word for word and marked:
  - ~~struck through~~ ⚠️: **superseded** (I.2.3 three-fifths clause, I.3.1 and I.3.2
    Senate selection and vacancies, I.4.2 December meeting date, II.1.3 original
    Electoral College, IV.2.3 fugitive slave clause)
  - <u>underlined</u> ⚠️: **modified** but still partly in force (I.9.4 direct taxes,
    II.1.6 succession, III.2.1 suits against States)
- [`current/amendments.md`](current/amendments.md): Amendments I–XXVII, with proposal and
  ratification dates and the National Archives notes on what each one changed.

### Sources

The text is the official National Archives transcription, fetched 2026-12-19. As of that
date there are still 27 ratified amendments.

- <https://www.archives.gov/founding-docs/constitution-transcript>
- <https://www.archives.gov/founding-docs/bill-of-rights-transcript>
- <https://www.archives.gov/founding-docs/amendments-11-27>

The raw pages are saved in [`source/archives.gov/`](source/archives.gov/).
`python3 scripts/build_current.py` rebuilds `current/` from them. The reference library's
document text is cached under `source/` too; `python3 scripts/fetch_reference.py` rebuilds
`reference/` (it needs `pip install beautifulsoup4 markdownify lxml`). Spelling and
punctuation follow the 1787 parchment (for example "chuse" and "defence").

## Review worksheets (Phase 2)

[`review/`](review/) has one worksheet per article, plus one for the Preamble and one for
the amendments:

| File | Covers | Clauses |
|---|---|---|
| `00-preamble.md` | Preamble | 1 |
| `01-article-i.md` | Legislative Branch | 53 |
| `02-article-ii.md` | Executive Branch | 13 |
| `03-article-iii.md` | Judicial Branch | 6 |
| `04-article-iv.md` | The States | 7 |
| `05-article-v.md` | Amending the Constitution | 1 |
| `06-article-vi.md` | Debts, Supremacy, Oaths | 3 |
| `07-article-vii.md` | Ratification | 1 |
| `08-amendments.md` | Amendments I–XXVII | 53 |

Each clause gets a **Decision** (Keep, Change, Remove or Move), **Proposed text** and
**Reasoning**. New clauses go under **Additions** at the end of each file. Each article
worksheet lists the amendments that touch it. In the amendments worksheet, each decision
also names the clause it **goes to** in the new body.

Every worksheet starts with `_pending_` decisions. `python3 scripts/build_review.py`
created them and will not overwrite an existing worksheet unless given `--force`.

## Notes for Phase 2

Some text is **spent** but was never formally superseded, so it is not marked above.
These clauses deserve a look in review:

- I.2.3: the first seat allocation ("New Hampshire … three, Massachusetts eight …")
- I.3.2: dividing the first Senate into three classes
- I.9.1: the slave-importation clause, protected only until 1808
- V.1: the 1808 proviso
- VI.1: debts carried over from the Confederation
- VII.1: ratification by nine States
- A12.1: the bracketed sentence superseded by A20.3
- A18: Prohibition, repealed by A21
- Transition and ratification-deadline sections: A17.3, A18.3, A20.5, A20.6, A21.3, A22.2
