"""Mechanical checks for a lesson note, based on the rules in CLAUDE.md.

Usage: python check_lesson.py path/to/lesson.md [more.md ...]
Prints one line per problem, grouped by check. Exit code 1 if any ERROR was found.
WARN lines are judgment calls for the reviewer to look at, not automatic failures.
"""
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    "### Revision summary",
    "### Words to know",
    "### Common mix-ups",
    "### Test yourself",
    "### Practical notes",
    "## My notes / practice",
]
EMOJI = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF⭐⬆↔-⇿✅❌⚠]"
)
MAX_WORDS = 25  # CLAUDE.md asks for "under about 20"; flag only the clearly long ones


def slug(heading: str) -> str:
    """GitHub anchor: lowercase, drop punctuation except hyphens and spaces, spaces become '-'."""
    text = heading.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def strip_code(lines):
    """Yield (line_number, line, in_code, fence_lang) for every line."""
    in_code, lang = False, ""
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            if not in_code:
                in_code, lang = True, line.strip()[3:].strip()
                yield n, line, True, lang
                continue
            in_code = False
            yield n, line, True, lang
            continue
        yield n, line, in_code, lang


def tables(lines):
    """Return a list of (start_line, [rows]) for every markdown table."""
    found, cur, start = [], [], 0
    for n, line in enumerate(lines, 1):
        if line.startswith("|"):
            if not cur:
                start = n
            cur.append(line.rstrip())
        elif cur:
            found.append((start, cur))
            cur = []
    if cur:
        found.append((start, cur))
    return found


def check(path: Path):
    problems = []  # (level, check, message)
    add = lambda lvl, chk, msg: problems.append((lvl, chk, msg))
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    rows = list(strip_code(lines))
    prose = [(n, l) for n, l, code, _ in rows if not code]

    # 1. Title line
    if not re.match(r"^# Lesson \d+ — .+", lines[0] if lines else ""):
        add("ERROR", "header", "First line must be '# Lesson N — Lesson name'.")
    if not any(l.startswith("**Course:**") and "**Completed:**" in l for l in lines[:5]):
        add("ERROR", "header", "Missing the **Course:** ... **Completed:** line under the title.")

    # 2. Header and footer navigation tables identical
    tbls = tables(lines)
    # Tables must not have empty cells (except the top-left header corner and an
    # empty last cell in a final row). Empty cells usually mean a "Use it when" column
    # was mixed with "Pick X" rows; make "Use it when" a row or column, not both.
    for start, trows in tbls:
        for i, row in enumerate(trows):
            if i == 1:
                continue  # separator row
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if i == 0:
                cells = cells[1:]
            if any(c == "" for c in cells):
                add("WARN", "tables", f"Line {start + i}: table row has an empty cell. Restructure the table (see CLAUDE.md section 2).")
    nav =[t for t in tbls if t[1][0].replace(" ", "").startswith("|Previous|Course|Next|")]
    if len(nav) != 2:
        add("ERROR", "navigation", f"Expected 2 navigation tables (header and footer), found {len(nav)}.")
    elif nav[0][1] != nav[1][1]:
        add("ERROR", "navigation", f"Header table (line {nav[0][0]}) and footer table (line {nav[1][0]}) differ.")
    if any(l.startswith(">") and "Previous" in l for l in lines[:10]):
        add("ERROR", "navigation", "Header uses a > blockquote; use the navigation table.")

    # 3. Required sections, in order
    headings = [(n, l.rstrip()) for n, l in prose if re.match(r"^#{2,4} ", l)]
    pos = []
    for req in REQUIRED_SECTIONS:
        hit = [n for n, h in headings if h == req]
        if not hit:
            add("ERROR", "sections", f"Missing section '{req}'.")
        else:
            pos.append((hit[0], req))
    if [p[1] for p in sorted(pos)] != [p[1] for p in pos]:
        add("ERROR", "sections", "Template sections are out of order (see CLAUDE.md section 5).")

    # 4. Revision summary contents
    body = "\n".join(lines)
    rs = body.split("### Revision summary", 1)[-1].split("\n### Words to know", 1)[0]
    if "**Purpose of this lesson:**" in rs:
        add("WARN", "summary", "'Purpose of this lesson' is no longer used; use an optional one-or-two-sentence 'Why it matters' line, or nothing.")
    # Comparisons should be tables: flag runs of 3+ bold-led bullets in the summary
    if re.search(r"(?m)(^- \*\*[^*]+\*\*.*\n){3,}", rs.split("#### Key takeaways", 1)[0]):
        add("WARN", "summary", "Run of 3+ bold-led bullets in the revision summary; a comparison or list of pieces reads better as a table.")
    if "#### Key takeaways" not in rs:
        add("ERROR", "summary", "Revision summary lacks '#### Key takeaways'.")
    rs_lines = len([l for l in rs.splitlines() if l.strip()])
    if rs_lines > 70:
        add("WARN", "summary", f"Revision summary has {rs_lines} non-blank lines; target is about 40.")

    # 5. On this page: every link resolves, every ##/### heading is linked
    anchors = {slug(h.lstrip("#")) for _, h in headings}
    otp = body.split("**On this page**", 1)
    if len(otp) < 2:
        add("ERROR", "on-this-page", "Missing '**On this page**' table.")
    else:
        block = otp[1].split("\n---", 1)[0]
        links = re.findall(r"\]\(#([^)]+)\)", block)
        for a in links:
            if a not in anchors:
                add("ERROR", "on-this-page", f"Link #{a} does not match any heading.")
        main = [slug(h.lstrip("#")) for _, h in headings if re.match(r"^#{2,3} ", h)]
        for a in main:
            if a not in links:
                add("ERROR", "on-this-page", f"Heading anchor #{a} is not listed in 'On this page'.")
        if [a for a in links if a in main] != [a for a in main if a in links]:
            add("ERROR", "on-this-page", "'On this page' rows are not in heading order.")

    # 6. Main sections separated by ---
    for n, h in headings:
        if h.startswith("### ") or h.startswith("## "):
            prev = [l for l in lines[: n - 1] if l.strip()]
            if prev and prev[-1].strip() != "---":
                add("WARN", "separators", f"Line {n} '{h}' is not preceded by a --- separator.")

    # 7. No FAQ section: Words to know, mix-ups, and Test yourself already cover it
    if re.search(r"(?m)^## FAQ\s*$", body):
        add("ERROR", "faq", "Remove the FAQ section (CLAUDE.md section 5); it only repeats the rest of the page.")
    if "**Remember this:**" in body:
        add("WARN", "padding", "'Remember this' quotes are no longer used; they repeat the section's opening definition.")

    # 8. Test yourself: 3-4 <details>
    ty = body.split("### Test yourself", 1)
    if len(ty) == 2:
        count = ty[1].split("\n### ", 1)[0].count("<details>")
        if not 3 <= count <= 4:
            add("ERROR", "test-yourself", f"Test yourself has {count} questions; rule is 3-4.")

    # 9. Common mix-ups: 4-6 rows
    mx = body.split("### Common mix-ups", 1)
    if len(mx) == 2:
        rows_ = [l for l in mx[1].split("\n### ", 1)[0].splitlines() if l.startswith("|")]
        if not 4 <= len(rows_) - 2 <= 6:
            add("ERROR", "mix-ups", f"Common mix-ups table has {len(rows_) - 2} rows; rule is 4-6.")

    # 10. Emoji and icons
    for n, l in enumerate(lines, 1):
        for ch in set(EMOJI.findall(l)):
            add("WARN", "emoji", f"Line {n}: icon or emoji '{ch}'. Allowed only in yes/no tables.")

    # 11. Warnings written as **Warning:**
    for n, l in prose:
        if re.search(r"\b(WARNING|Caution|CAUTION)\b", l) or re.search(r"\*\*Warning\*\*(?!:)", l):
            add("ERROR", "warnings", f"Line {n}: write warnings as '**Warning:**'.")

    # 11b. The note is a standalone reference guide: never mention the course, video, slides, and so on.
    #      Checks every line (headings and tables too), except the header line and navigation tables.
    course_ref = re.compile(
        r"\b(the|this|that) (course|video|lecture|slides?|study guide|instructor)\b"
        r"|\b(course|video|lecture|instructor)'s\b"
        r"|\bnot the course\b|\bin (the|this) course\b", re.I)
    for n, l in enumerate(lines, 1):
        if l.startswith("**Course:**") or "Course index" in l:
            continue
        m = course_ref.search(l)
        if m:
            add("ERROR", "course-ref", f"Line {n}: mentions the course ('{m.group(0)}'). "
                "State the fact plainly; write 'a later lesson' for pointers.")

    # 11c. AWS terminology: name every AWS thing by its official AWS name (CLAUDE.md section 2b).
    #      Prose and tables only; code blocks, the header line, and navigation tables are skipped.
    aws_terms = [
        ("ERROR", r"\bnetwork cards?\b", "elastic network interface (ENI)"),
        ("ERROR", r"\bfirewall rules?\b", "security group rules (or network ACL rules)"),
        ("WARN", r"(?<!virtual )\bfirewalls?\b(?! appliance)", "security group or network ACL; 'acts as a virtual firewall' is fine in a definition"),
        ("WARN", r"\bprivate network\b", "VPC (a virtual network), or Docker's bridge network"),
        ("WARN", r"\bVPC pieces?\b", "VPC component"),
    ]
    if not path.parent.name.startswith("01-"):   # Section 1 teaches generic, pre-AWS ideas (a container host, a machine)
        aws_terms.append(("ERROR", r"(?<!called a )\bcontainer hosts?\b", "container instance"))
        aws_terms.append(("WARN", r"(?<!Amazon )(?<!virtual )\bmachines?\b(?! Image)", "EC2 instance, container instance, or resource"))
    for n, l in prose:
        if l.startswith("**Course:**") or "Course index" in l or l.startswith("# "):
            continue
        for lvl, pat, use in aws_terms:
            m = re.search(pat, l, re.I)
            if m:
                add(lvl, "aws-terms", f"Line {n}: '{m.group(0)}' is not the AWS name; use {use}.")

    # 12. Code fences: language set, no ASCII box art
    fence_open = False
    for n, l in enumerate(lines, 1):
        if l.lstrip().startswith("```"):
            if not fence_open and l.strip() == "```":
                add("ERROR", "code", f"Line {n}: code block has no language (use text, mermaid, powershell, ...).")
            fence_open = not fence_open
    for n, l, code, lang in rows:
        if code and lang not in ("mermaid", "text") and re.search(r"\+-{3,}\+|[┌┐└┘│─]{3,}", l):
            add("WARN", "diagrams", f"Line {n}: looks like ASCII box art; use Mermaid.")

    # 13. Secrets and real account data
    for n, l in enumerate(lines, 1):
        for acct in re.findall(r"(?<!\d)\d{12}(?!\d)", l):
            if acct != "123456789012":
                add("ERROR", "secrets", f"Line {n}: 12-digit number {acct} may be a real account ID.")
        if re.search(r"\bAKIA[0-9A-Z]{16}\b", l):
            add("ERROR", "secrets", f"Line {n}: looks like an AWS access key.")

    # 14. Links: no local paths, relative files exist
    for n, l in prose:
        for target in re.findall(r"\]\(([^)\s]+)\)", l):
            if re.match(r"^(file:|[A-Za-z]:[\\/])", target):
                add("ERROR", "links", f"Line {n}: local path link '{target}' breaks on GitHub.")
            elif not re.match(r"^(https?:|#|mailto:)", target):
                file_part, _, anchor = target.partition("#")
                linked = path.parent / file_part
                if not linked.exists():
                    add("WARN", "links", f"Line {n}: linked file '{target}' does not exist (yet).")
                elif anchor and linked.suffix == ".md":
                    heads = {slug(h) for h in re.findall(r"^#{1,6} (.+)$", linked.read_text(encoding="utf-8"), re.M)}
                    if anchor not in heads:
                        add("ERROR", "links", f"Line {n}: '{target}' points to a heading that does not exist.")

    # 15. Practice section ends with cleanup
    pr = body.split("## My notes / practice", 1)
    if len(pr) == 2:
        sec = pr[1].split("\n| Previous", 1)[0].lower()
        if "- [ ]" not in sec:
            add("ERROR", "practice", "My notes / practice has no '- [ ]' tasks.")
        if "clean" not in sec:
            add("ERROR", "practice", "My notes / practice has no cleanup step.")

    # 16. Long sentences in prose (skip tables, headings, code)
    for n, l in prose:
        s = l.strip()
        if not s or s.startswith(("|", "#", "<", "!", "[")):
            continue
        s = re.sub(r"`[^`]*`", "x", s)
        s = re.sub(r"\]\([^)]*\)", "]", s)
        for sentence in re.split(r"(?<=[.?!])\s+|(?<=[.?!][\"”])\s+", s):
            words = len(sentence.split())
            if words > MAX_WORDS:
                add("WARN", "plain-english", f"Line {n}: {words}-word sentence: \"{sentence[:80]}...\"")

    # 16b. Teach step by step (CLAUDE.md section 2a)
    #   Small tables: flag any table wider than 4 columns (including a blank label column).
    for start, trows in tbls:
        if trows[0].replace(" ", "").startswith("|Previous|Course|Next|"):
            continue
        cols = len(trows[0].strip().strip("|").split("|"))
        if cols > 4:
            add("WARN", "step-by-step", f"Line {start}: table has {cols} columns; keep tables to 2-4 columns (CLAUDE.md 2a, habit 5).")
    #   Follow the request: at least one "Let's follow" numbered trace in the body.
    main_body = body.split("\n### Common mix-ups", 1)[0].split("\n### Words to know", 1)[-1]
    if not re.search(r"(?m)^#### Let's follow", main_body):
        add("WARN", "step-by-step", "No '#### Let's follow ...' walkthrough in the body; trace at least one process step by step (CLAUDE.md 2a, habit 3).")
    #   Important lines at the point of confusion, written as **Important:**.
    if "**Important:**" not in main_body:
        add("WARN", "step-by-step", "No '**Important:**' line in the body; add one where a beginner would go wrong (CLAUDE.md 2a, habit 6).")
    for n, l in prose:
        if re.search(r"\*\*Important\*\*(?!:)|^Important:", l.strip()):
            add("ERROR", "step-by-step", f"Line {n}: write key points as '**Important:**'.")
    #   Self-check line at the end of Test yourself.
    if len(ty) == 2 and "You should be able to explain these without looking:" not in ty[1].split("\n### ", 1)[0]:
        add("WARN", "step-by-step", "Test yourself does not end with 'You should be able to explain these without looking:' (CLAUDE.md 2a, habit 7).")

    # 17. Size
    text_lines = len([1 for _, l in prose if l.strip()])
    if text_lines > 450:
        add("WARN", "length", f"{text_lines} non-blank text lines outside code blocks; target is 250-400.")

    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    failed = False
    for arg in sys.argv[1:]:
        p = Path(arg)
        problems = check(p)
        errors = sum(1 for lvl, _, _ in problems if lvl == "ERROR")
        warns = len(problems) - errors
        print(f"== {p} : {errors} error(s), {warns} warning(s)")
        for lvl, chk, msg in sorted(problems, key=lambda x: (x[0] != "ERROR", x[1])):
            print(f"  {lvl:5} [{chk}] {msg}")
        failed |= errors > 0
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
