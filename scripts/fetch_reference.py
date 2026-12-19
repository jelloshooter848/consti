#!/usr/bin/env python3
"""Fetch the founding-era reference library into reference/.

Sources:
  - Avalon Project, Yale Law School (avalon.law.yale.edu): most documents,
    Madison's Notes and the Federalist Papers.
  - Teaching American History (teachingamericanhistory.org): Anti-Federalist
    writings, which Avalon does not carry. Only the primary text is kept.

Each page's document text (not the whole page) is cached under
source/<host>/ so the Markdown can be rebuilt without refetching. Delete a
cached file to fetch it again.

Needs: beautifulsoup4, markdownify, lxml  (pip install beautifulsoup4 markdownify lxml)
Usage: python3 scripts/fetch_reference.py
"""
import re
import time
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference"
CACHE = ROOT / "source"
FETCHED = "2026-12-19"
AVALON = "https://avalon.law.yale.edu/"
TAH = "https://teachingamericanhistory.org/document/"

# (output path, source URL, title, date, relevance note)
# Titles of None are taken from the page.
DOCS = [
    # --- Precursors ---------------------------------------------------------
    ("01-precursors/magna-carta-1215", AVALON + "medieval/magna.asp",
     "Magna Carta", "1215",
     "Limits on the Crown; origin of due process and the jury (A5.1, A6.1, A7.1)."),
    ("01-precursors/mayflower-compact-1620", AVALON + "17th_century/mayflower.asp",
     "Mayflower Compact", "November 11, 1620",
     "Early self-government by the consent of the governed (PRE)."),
    ("01-precursors/fundamental-orders-1639", AVALON + "17th_century/order.asp",
     "Fundamental Orders of Connecticut", "January 14, 1639",
     "Often called the first written constitution in the colonies."),
    ("01-precursors/english-bill-of-rights-1689", AVALON + "17th_century/england.asp",
     "English Bill of Rights", "1689",
     "Source of the bans on excessive bail and cruel punishment (A8.1), the right to "
     "petition (A1.1), arms (A2.1), and limits on standing armies (I.8.12)."),
    ("01-precursors/albany-plan-1754", AVALON + "18th_century/albany.asp",
     "Albany Plan of Union", "1754",
     "Franklin's first proposal for a union of the colonies."),
    ("01-precursors/virginia-declaration-of-rights-1776", AVALON + "18th_century/virginia.asp",
     "Virginia Declaration of Rights", "June 12, 1776",
     "George Mason's bill of rights; the main model for Amendments I–X."),

    # --- Independence -------------------------------------------------------
    ("02-independence/declarations-and-resolves-1774", AVALON + "18th_century/resolves.asp",
     "Declarations and Resolves of the First Continental Congress", "October 14, 1774",
     "The colonies' list of rights and grievances before independence."),
    ("02-independence/causes-of-taking-up-arms-1775", AVALON + "18th_century/arms.asp",
     "Declaration of the Causes and Necessity of Taking Up Arms", "July 6, 1775", ""),
    ("02-independence/lee-resolution-1776", AVALON + "18th_century/lee.asp",
     "Lee Resolution", "June 7, 1776",
     "The motion for independence, foreign alliances and a confederation."),
    ("02-independence/declaration-of-independence-1776", AVALON + "18th_century/declare.asp",
     "Declaration of Independence", "July 4, 1776",
     "The founding statement of purpose. Its grievances explain many clauses, "
     "e.g. A3.1 (quartering), III.1.1 (judges' tenure), I.8.12 (standing armies)."),

    # --- Confederation ------------------------------------------------------
    ("03-confederation/articles-of-confederation", AVALON + "18th_century/artconf.asp",
     "Articles of Confederation", "Ratified March 1, 1781",
     "The government the Constitution replaced. Compare clause by clause to see what "
     "the framers fixed: taxation, commerce, an executive, courts, amendment."),
    ("03-confederation/northwest-ordinance-1787", AVALON + "18th_century/nworder.asp",
     "Northwest Ordinance", "July 13, 1787",
     "Territories and admission of new States (IV.3.1, IV.3.2); banned slavery in the "
     "Northwest Territory (compare A13)."),
    ("03-confederation/annapolis-convention-1786", AVALON + "18th_century/annapoli.asp",
     "Proceedings of the Annapolis Convention", "September 11–14, 1786",
     "The failed commercial convention that called for the Philadelphia convention."),
    ("03-confederation/congress-calls-convention-1787", AVALON + "18th_century/const04.asp",
     "Resolution of Congress Calling the Federal Convention", "February 21, 1787",
     "The convention's mandate: 'for the sole and express purpose of revising the "
     "Articles of Confederation'."),

    # --- Federal Convention -------------------------------------------------
    ("05-convention/plans/virginia-plan", AVALON + "18th_century/vatexta.asp",
     "The Virginia Plan (Randolph)", "May 29, 1787",
     "The working draft for the convention: three branches, a bicameral legislature "
     "apportioned by population, a congressional veto on State laws."),
    ("05-convention/plans/pinckney-plan", AVALON + "18th_century/pinckney.asp",
     "The Pinckney Plan", "May 29, 1787", ""),
    ("05-convention/plans/new-jersey-plan", AVALON + "18th_century/patexta.asp",
     "The New Jersey Plan (Paterson)", "June 15, 1787",
     "The small-State alternative: amend the Articles, keep equal State votes."),
    ("05-convention/plans/hamilton-plan", AVALON + "18th_century/hamtexta.asp",
     "The Hamilton Plan", "June 18, 1787",
     "A strong national government with an executive and Senate serving during good behavior."),
    ("05-convention/constitution-in-madisons-notes-sept-12", AVALON + "18th_century/constmad.asp",
     "The Constitution as Reported by the Committee of Style", "September 12, 1787",
     "The near-final draft; compare with the signed text to see the last changes."),
    ("05-convention/washington-transmittal-letter", AVALON + "18th_century/translet.asp",
     "Letter of the President of the Federal Convention Transmitting the Constitution",
     "September 17, 1787",
     "Washington's explanation of the compromises: 'the result of a spirit of amity'."),
    ("05-convention/convention-resolution-submitting", AVALON + "18th_century/ressub01.asp",
     "Resolution of the Federal Convention Submitting the Constitution to Congress",
     "September 17, 1787", "How the new government was to be started up (VII.1)."),
    ("05-convention/other-notes/yates", AVALON + "18th_century/yates.asp",
     "Notes of Robert Yates (New York)", "1787", "Covers May 25 to July 5; Yates left the convention days later in protest."),
    ("05-convention/other-notes/king", AVALON + "18th_century/king.asp", "Notes of Rufus King (Massachusetts)", "1787", ""),
    ("05-convention/other-notes/hamilton", AVALON + "18th_century/const05.asp", "Notes of Alexander Hamilton (New York)", "1787", ""),
    ("05-convention/other-notes/pierce", AVALON + "18th_century/pierce.asp", "Notes of William Pierce (Georgia)", "1787",
     "Includes Pierce's character sketches of the delegates."),
    ("05-convention/other-notes/mchenry", AVALON + "18th_century/mchenry.asp", "Papers of James McHenry (Maryland)", "1787", ""),
    ("05-convention/other-notes/paterson", AVALON + "18th_century/patterson.asp", "Notes of William Paterson (New Jersey)", "1787", ""),

    # --- Ratification -------------------------------------------------------
    ("06-ratification/congress-submits-to-states", AVALON + "18th_century/ressub02.asp",
     "Resolution of Congress Submitting the Constitution to the States",
     "September 28, 1787", ""),
    ("06-ratification/anti-federalist/mason-objections", TAH + "objections-of-george-mason-to-proposed-federal-constitution/",
     "George Mason's Objections to the Constitution", "October 1787",
     "Mason refused to sign; his first objection is the lack of a bill of rights."),
    ("06-ratification/anti-federalist/pennsylvania-minority-dissent",
     TAH + "the-address-and-reasons-of-dissent-of-the-minority-of-the-convention-of-the-state-of-pennsylvania-to-their-constituents/",
     "The Address and Reasons of Dissent of the Minority of the Pennsylvania Convention",
     "December 18, 1787",
     "Lists the amendments the minority wanted; many became the Bill of Rights."),
    ("06-ratification/anti-federalist/centinel-01", TAH + "centinel-i/",
     "Centinel I", "October 5, 1787", ""),
    ("06-ratification/anti-federalist/cato-03", TAH + "cato-iii/",
     "Cato III", "October 25, 1787", "On the size of the republic and the executive."),
]

ROMANS = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii",
          "xiii", "xiv", "xv", "xvi"]
for n in range(1, 6):
    DOCS.append((f"06-ratification/anti-federalist/federal-farmer-{n:02d}",
                 TAH + f"federal-farmer-{ROMANS[n - 1]}/", f"Federal Farmer {ROMANS[n - 1].upper()}",
                 "October 1787", ""))
BRUTUS_NOTES = {
    1: "Whether a republic can work over so large a territory; necessary and proper (I.8.18).",
    2: "The need for a bill of rights.",
    11: "The federal judiciary (III); with XII–XV, the classic critique of judicial power.",
}
for n in range(1, 17):
    DOCS.append((f"06-ratification/anti-federalist/brutus-{n:02d}",
                 TAH + f"brutus-{ROMANS[n - 1]}/", f"Brutus {ROMANS[n - 1].upper()}",
                 "1787–1788", BRUTUS_NOTES.get(n, "")))

RATIFICATIONS = [
    ("01-delaware", "ratde", "Delaware", "December 7, 1787"),
    ("02-pennsylvania", "ratpa", "Pennsylvania", "December 12, 1787"),
    ("03-new-jersey", "ratnj", "New Jersey", "December 18, 1787"),
    ("04-georgia", "ratga", "Georgia", "January 2, 1788"),
    ("05-connecticut", "ratct", "Connecticut", "January 8, 1788"),
    ("06-massachusetts", "ratma", "Massachusetts", "February 6, 1788"),
    ("07-maryland", "ratme", "Maryland", "April 28, 1788"),
    ("08-south-carolina", "ratsc", "South Carolina", "May 23, 1788"),
    ("09-new-hampshire", "ratnh", "New Hampshire", "June 21, 1788"),
    ("10-virginia", "ratva", "Virginia", "June 26, 1788"),
    ("11-new-york", "ratny", "New York", "July 26, 1788"),
    ("12-north-carolina", "ratnc", "North Carolina", "November 21, 1789"),
    ("13-rhode-island", "ratri", "Rhode Island", "May 29, 1790"),
]
AMENDING_STATES = {"Massachusetts", "South Carolina", "New Hampshire", "Virginia",
                   "New York", "North Carolina", "Rhode Island"}
for slug, page, state, date in RATIFICATIONS:
    note = ("Includes the amendments this State recommended; compare with Amendments I–X."
            if state in AMENDING_STATES else "")
    DOCS.append((f"06-ratification/state-ratifications/{slug}",
                 AVALON + f"18th_century/{page}.asp",
                 f"Ratification of the Constitution by {state}", date, note))

DOCS += [
    ("07-bill-of-rights/twelve-amendments-proposed-1789", AVALON + "18th_century/resolu02.asp",
     "Resolution of the First Congress Submitting Twelve Amendments", "September 25, 1789",
     "Twelve proposed: ten became Amendments I–X, the second became A27 in 1992, and "
     "the first (House size) was never ratified."),
]

STATE_CONSTITUTIONS = [
    ("1776-01-new-hampshire", "nh09", "New Hampshire", "January 5, 1776"),
    ("1776-03-south-carolina", "sc01", "South Carolina", "March 26, 1776"),
    ("1776-06-virginia", "va05", "Virginia", "June 29, 1776"),
    ("1776-07-new-jersey", "nj15", "New Jersey", "July 2, 1776"),
    ("1776-09-delaware", "de02", "Delaware", "September 10, 1776"),
    ("1776-09-pennsylvania", "pa08", "Pennsylvania", "September 28, 1776"),
    ("1776-11-maryland", "ma02", "Maryland", "November 11, 1776"),
    ("1776-12-north-carolina", "nc07", "North Carolina", "December 18, 1776"),
    ("1777-02-georgia", "ga02", "Georgia", "February 5, 1777"),
    ("1777-04-new-york", "ny01", "New York", "April 20, 1777"),
    ("1777-07-vermont", "vt01", "Vermont", "July 8, 1777"),
    ("1778-03-south-carolina", "sc02", "South Carolina", "March 19, 1778"),
    ("1780-06-massachusetts", None, "Massachusetts", "June 15, 1780"),
    ("1786-07-vermont", "vt02", "Vermont", "July 4, 1786"),
]
# Avalon's links for these are broken (404); use Teaching American History instead.
STATE_URL_OVERRIDES = {
    "Virginia": TAH + "constitution-of-virginia/",
    "Maryland": TAH + "constitution-of-maryland/",
    "Massachusetts": TAH + "massachusetts-declaration-of-rights-and-constitution/",
}
STATE_NOTES = {
    "Pennsylvania": "Radical model: one-house legislature, plural executive.",
    "New York": "Strong single governor; a model for Article II.",
    "Virginia": "Jefferson's draft lost; Mason's text adopted with the Declaration of Rights.",
    "Massachusetts": "John Adams's design and the oldest written constitution still in force. "
                     "PARTIAL: only Part the First (Declaration of Rights) is included; the "
                     "Frame of Government is not available from these sources.",
}
for slug, page, state, date in sorted(STATE_CONSTITUTIONS):
    note = STATE_NOTES.get(state, "") if not slug.startswith("1778") else ""
    url = STATE_URL_OVERRIDES.get(state, AVALON + f"18th_century/{page}.asp")
    DOCS.append((f"04-state-constitutions/{slug}", url,
                 f"Constitution of {state}", date, note))


# --- Fetching and conversion -------------------------------------------------

def fetch(url):
    """Return the document fragment for url, from cache or the network."""
    host, path = re.match(r"https://([^/]+)/(.*)", url).groups()
    path = path.rstrip("/") or "index"
    cached = CACHE / host / (path.replace("/", "__") + ".html")
    if cached.exists():
        return cached.read_text(encoding="utf-8")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (reference archive)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read().decode(r.headers.get_content_charset() or "latin-1", "replace")
            break
        except Exception as e:  # noqa: BLE001
            if attempt == 3:
                raise RuntimeError(f"{url}: {e}") from e
            time.sleep(2 ** attempt)
    frag = extract(url, raw)
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(frag, encoding="utf-8")
    time.sleep(0.5)  # be polite to the source sites
    return frag


NAV_TABLE = re.compile(r"Previous Document|Next Document|Century Page|Constitution Page|"
                       r"Avalon Home|Document Collections|^\s*Contents\s*$")


def extract(url, raw):
    """Cut the page down to the document's own title and text, as HTML."""
    # lxml copes with Avalon's unbalanced tags; html.parser closes the document early.
    soup = BeautifulSoup(raw, "lxml")
    if "teachingamericanhistory.org" in url:
        title = (soup.title.string or "").split(" - Teaching American History")[0].strip()
        body = soup.select_one(".elementor-widget-theme-post-content")
        return f"<h1>{title}</h1>\n{body}"
    body = soup.select_one(".text-properties") or soup.body
    title_div = body.select_one(".document-title")
    title = title_div.get_text(" ", strip=True) if title_div else ""
    if title_div:
        title_div.decompose()
    for tag in body.find_all(["img", "script", "style", "form"]):
        tag.decompose()
    # Avalon lays pages out with tables. Drop the navigation ones and turn the rest
    # (headers, source citations) into plain paragraphs.
    for t in body.find_all("table"):
        if t.decomposed:
            continue
        if "site-menu" in (t.get("class") or []) or NAV_TABLE.search(t.get_text(" ", strip=True)):
            t.decompose()
    for t in body.find_all("table"):
        if t.decomposed:
            continue
        div = soup.new_tag("div")
        for cell in t.find_all(["td", "th"]):
            if cell.find(["h1", "h2", "h3", "h4", "h5", "h6", "p", "div"]):
                # Already has block structure (e.g. Federalist headers): keep it.
                for child in list(cell.contents):
                    div.append(child.extract())
            else:
                p = soup.new_tag("p")
                for child in list(cell.contents):
                    p.append(child.extract())
                div.append(p)
        t.replace_with(div)
    return f"<h1>{title}</h1>\n{body.decode_contents()}"


def to_markdown(frag):
    """Return (page title, markdown body)."""
    soup = BeautifulSoup(frag, "lxml")
    h1 = soup.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else ""
    if h1:
        h1.decompose()
    md = markdownify(str(soup), heading_style="ATX", strip=["a", "font", "span"],
                     bullets="-")
    md = md.replace("\xa0", " ")
    # Headings wrapped in bold come out as "**### text**"; make them plain headings.
    md = re.sub(r"^\*\*(#{1,6} )(.*?)\*\*$", r"\1\2", md, flags=re.M)
    # Stray navigation rows (e.g. Federalist 54 has a <tr> outside any table).
    md = re.sub(r"^\|.*(Previous Document|Next Document).*\|[ \t]*\n(\|[- |]+\|[ \t]*\n)?", "", md, flags=re.M)
    # Avalon cross-links that survive as plain text.
    md = re.sub(r"^(Madison Debates Contents|\*\*(Annapolis Convention|Madison Debates|Federalist Papers|"
                r"U\. S\. Constitution|See Also [^*]*|See Discussion [^*]*)\*\*)[ \t]*$\n?", "", md, flags=re.M)
    # Avalon's page footer, where broken markup pulls it into the document.
    md = re.sub(r"\n[^\n]*© 2008 Lillian Goldman Law Library.*$", "\n", md, flags=re.S)
    # Bold wrapped around a heading, possibly spanning lines.
    md = re.sub(r"\*\*(#{1,6} [^*]+?)\*\*",
                lambda m: re.sub(r"\s*\n\s*(#{1,6} )?", " ", m.group(1)), md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    # Drop Avalon's trailing navigation and copyright boilerplate.
    md = re.sub(r"\n\s*(\*\*)?(Previous Document|Contents|Next Document)(\*\*)?\s*(\|.*)?$", "",
                md, flags=re.S)
    return title, md.strip()


def header(title, date, url, note, author=None):
    lines = [f"# {title}\n"]
    meta = []
    if date:
        meta.append(f"**Date:** {date}")
    if author:
        meta.append(f"**Author:** {author}")
    lines.append("> " + " · ".join(meta) if meta else "")
    if note:
        lines.append(">\n> **Why it matters here:** " + note)
    lines.append(f">\n> **Source:** <{url}> (fetched {FETCHED})\n")
    return "\n".join(l for l in lines if l is not None) + "\n"


def write(rel, text):
    path = REF / (rel + ".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


FAILED = []


def build_docs():
    for rel, url, title, date, note in DOCS:
        try:
            page_title, md = to_markdown(fetch(url))
        except RuntimeError as e:
            print("FAILED", rel, e)
            FAILED.append(rel)
            continue
        write(rel, header(title or page_title, date, url, note) + "\n" + md)
        print("ok", rel)


# --- Collections ---------------------------------------------------------------

FEDERALIST_GROUPS = [
    (1, 1, "Introduction", ""),
    (2, 14, "The utility of the Union; dangers of disunion; No. 10 on faction", "PRE"),
    (15, 22, "Failures of the Articles of Confederation", ""),
    (23, 36, "Energy in government: defense and taxation", "I.8.1, I.8.12–I.8.16, I.8.18"),
    (37, 46, "Republican and federal principles; Nos. 41–46 on the powers granted", "I.8, I.10, VI.2"),
    (47, 51, "Separation of powers; checks and balances (No. 51)", "I.1.1, II.1.1, III.1.1"),
    (52, 61, "The House of Representatives", "I.2, I.4.1"),
    (62, 66, "The Senate; treaties; impeachment", "I.3, II.2.2"),
    (67, 77, "The Executive", "II"),
    (78, 83, "The Judiciary (No. 78: judicial review)", "III"),
    (84, 85, "Objections answered (No. 84: against a bill of rights); conclusion", "A1–A10"),
]


def federalist_meta(md):
    """Split a paper's heading into (title, publication line, author)."""
    head = []
    for line in md.splitlines():
        if line.strip().startswith("To the People"):
            break
        text = line.strip(" #*_")
        if text:
            head.append(text)
    head = re.sub(r"\s+", " ", " ".join(head)).strip()
    m = re.search(r"\s((?:HAMILTON|MADISON|JAY)(?:\s+(?:AND|OR)\s+(?:HAMILTON|MADISON|JAY))?)\.?$", head)
    author = m.group(1).title().replace(" Or ", " or ").replace(" And ", " and ") if m else ""
    if m:
        head = head[:m.start()].strip()
    m = re.search(r"\s(For the Independent Journal|From the New York Packet|From the Daily Advertiser|"
                  r"From MCLEAN's Edition|For the New York Packet|From The New York Packet)", head, re.I)
    title, pub = (head[:m.start()].strip(" :"), head[m.start():].strip()) if m else (head, "")
    title = re.sub(r"\b(Continued|Considered)\s+(?=[A-Z])", r"\1: ", title)
    return title, pub, author


def build_federalist():
    rows = []
    for n in range(1, 86):
        url = AVALON + f"18th_century/fed{n:02d}.asp"
        _, md = to_markdown(fetch(url))
        subtitle, pub, author = federalist_meta(md)
        title = f"The Federalist No. {n}: {subtitle}"
        write(f"06-ratification/federalist/{n:02d}",
              header(title, pub or "1787–1788", url, "", author) + "\n" + md)
        rows.append((n, subtitle, author))
    print("ok federalist 1-85")

    out = ["# The Federalist Papers\n",
           "Eighty-five essays by Alexander Hamilton, James Madison and John Jay, published "
           "as \"Publius\" in New York newspapers in 1787–1788 to argue for ratification. "
           f"Text from the Avalon Project (<{AVALON}subject_menus/fed.asp>).\n",
           "## By topic\n", "| Nos. | Topic | Clauses |", "|---|---|---|"]
    for a, b, topic, clauses in FEDERALIST_GROUPS:
        nos = f"{a}" if a == b else f"{a}–{b}"
        out.append(f"| {nos} | {topic} | {clauses} |")
    out += ["", "## All papers\n", "| No. | Title | Author |", "|---|---|---|"]
    for n, subtitle, author in rows:
        out.append(f"| [{n}]({n:02d}.md) | {subtitle} | {author} |")
    write("06-ratification/federalist/README", "\n".join(out))


MONTHS = {"5": "May", "6": "June", "7": "July", "8": "August", "9": "September"}


def build_madison():
    index_html = fetch(AVALON + "subject_menus/debcont.asp")
    pages = sorted(set(re.findall(r"debates_(\d+)\.asp", index_html)),
                   key=lambda p: (int(p[0]), int(p[1:3])))
    rows = []
    for p in pages:
        url = AVALON + f"18th_century/debates_{p}.asp"
        _, md = to_markdown(fetch(url))
        if p == "514525":
            label, fname = "May 14–25, 1787", "0514-0525"
        else:
            label = f"{MONTHS[p[0]]} {int(p[1:])}, 1787"
            fname = f"0{p[0]}{p[1:]}"
        write(f"05-convention/madisons-notes/{fname}",
              header(f"Madison's Notes of Debates: {label}", label, url, "", "James Madison")
              + "\n" + md)
        rows.append((fname, label))
    print(f"ok madison's notes ({len(rows)} days)")

    out = ["# Madison's Notes of Debates in the Federal Convention of 1787\n",
           "James Madison's day-by-day record of the convention, the fullest account of how "
           "each clause was argued over. The convention met in secret, so these notes (first "
           "published in 1840) are the main source for why the text says what it does. "
           f"Text from the Avalon Project (<{AVALON}subject_menus/debcont.asp>).\n",
           "| Day | File |", "|---|---|"]
    for fname, label in rows:
        out.append(f"| {label} | [{fname}.md]({fname}.md) |")
    write("05-convention/madisons-notes/README", "\n".join(out))


SECTIONS = {
    "01-precursors": ("Precursors",
                      "English and colonial documents the framers drew on."),
    "02-independence": ("Independence", "From the First Continental Congress to July 4, 1776."),
    "03-confederation": ("The Confederation",
                         "The first national government, and the call to revise it."),
    "04-state-constitutions": ("State Constitutions, 1776–1786",
                               "The States' own experiments, which the framers knew firsthand."),
    "05-convention": ("The Federal Convention, 1787", ""),
    "05-convention/plans": ("Plans Presented to the Convention", ""),
    "05-convention/other-notes": ("Other Delegates' Notes",
                                  "Shorter records that fill gaps in Madison's notes."),
    "06-ratification": ("Ratification, 1787–1790", ""),
    "06-ratification/anti-federalist": ("Anti-Federalist Writings (selection)",
                                        "The case against ratification. Many of these objections "
                                        "led to the Bill of Rights."),
    "06-ratification/state-ratifications": ("State Ratifications", ""),
    "07-bill-of-rights": ("The Bill of Rights", ""),
}

NOT_YET = [
    "Massachusetts Constitution of 1780, Part the Second (Frame of Government)",
    "Madison's speech introducing the Bill of Rights in Congress (June 8, 1789) and the "
    "Jefferson–Madison letters on a bill of rights",
    "Debates in the State ratifying conventions (Elliot's Debates), e.g. Patrick Henry and "
    "Madison in Virginia, Hamilton and Melancton Smith in New York",
    "More Anti-Federalist essays (Federal Farmer VI–XVIII, Centinel II–XVIII, Cato I–VII)",
    "Farrand's Records of the Federal Convention (the convention's journal and all notes together)",
    "Material on how the text has been read since: the Constitution Annotated (congress.gov) "
    "and leading cases",
]


def build_index():
    by_dir = {}
    for rel, url, title, date, note in DOCS:
        d, name = rel.rsplit("/", 1)
        by_dir.setdefault(d, []).append((name, title, date, note, url))
    out = ["# Reference Library\n",
           "Documents behind the Constitution, for checking what a clause was meant to do "
           "before we keep, change or remove it. Every file starts with its date, source and, "
           "where useful, a note on which clauses it bears on (using the clause IDs from "
           "[`current/`](../current/)).\n",
           f"Fetched {FETCHED} from the [Avalon Project](https://avalon.law.yale.edu/) at Yale "
           "Law School and, for the Anti-Federalists and three State constitutions, "
           "[Teaching American History](https://teachingamericanhistory.org/). Spelling follows "
           "those editions. Rebuild with `python3 scripts/fetch_reference.py`.\n",
           "## Collections\n",
           "- [The Federalist Papers](06-ratification/federalist/README.md): all 85, with a "
           "topic-to-clause guide.",
           "- [Madison's Notes of Debates](05-convention/madisons-notes/README.md): every day of "
           "the convention, May 25 to September 17, 1787.\n"]
    for d in ["01-precursors", "02-independence", "03-confederation", "04-state-constitutions",
              "05-convention", "05-convention/plans", "05-convention/other-notes",
              "06-ratification", "06-ratification/anti-federalist",
              "06-ratification/state-ratifications", "07-bill-of-rights"]:
        heading, blurb = SECTIONS[d]
        out.append(f"## {heading}\n")
        if blurb:
            out.append(blurb + "\n")
        out += ["| Document | Date | Why it matters here |", "|---|---|---|"]
        if d == "05-convention":
            out.append("| [Madison's Notes of Debates](05-convention/madisons-notes/README.md) "
                       "| May 25 – Sept 17, 1787 | The main record of why each clause reads as it does. |")
        if d == "06-ratification":
            out.append("| [The Federalist Papers](06-ratification/federalist/README.md) "
                       "| 1787–1788 | The authors' own explanation of the design, clause by clause. |")
        for name, title, date, note, url in by_dir.get(d, []):
            if title is None:
                title = BeautifulSoup(fetch(url), "lxml").h1.get_text(" ", strip=True)
            out.append(f"| [{title}]({d}/{name}.md) | {date} | {note} |")
        out.append("")
    out.append("## Modern Commentary\n")
    out.append("Present-day reform arguments (video transcripts), with fact-check notes and the "
               "proposals mapped to clauses: see [08-modern-commentary](08-modern-commentary/README.md). "
               "These files are added by hand, not fetched by this script.\n")
    out.append("## Not included yet\n")
    out += [f"- {x}" for x in NOT_YET]
    write("README", "\n".join(out))
    print("ok reference/README.md")


if __name__ == "__main__":
    build_docs()
    build_federalist()
    build_madison()
    build_index()
    if FAILED:
        print("Not fetched:", ", ".join(FAILED))
