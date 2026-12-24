import re
from app.services.skill_extractor import extract_skills

STRONG_ACTION_VERBS = {
    "accelerated", "achieved", "architected", "automated", "built", "championed",
    "collaborated", "consolidated", "constructed", "coordinated", "created",
    "cut", "decreased", "delivered", "deployed", "designed", "developed",
    "devised", "directed", "drove", "eliminated", "engineered", "enhanced",
    "established", "evaluated", "executed", "expanded", "expedited", "facilitated",
    "formulated", "founded", "generated", "grew", "implemented", "improved",
    "increased", "initiated", "innovated", "integrated", "introduced", "launched",
    "led", "maintained", "managed", "mentored", "migrated", "modernized",
    "monitored", "negotiated", "operated", "optimized", "orchestrated", "organized",
    "owned", "partnered", "pioneered", "planned", "produced", "programmed",
    "published", "re-architected", "rebuilt", "reduced", "refactored", "refined",
    "released", "remediated", "repaired", "replaced", "researched", "resolved",
    "restructured", "revamped", "scaled", "secured", "shaped", "shipped",
    "simplified", "solved", "spearheaded", "standardized", "streamlined",
    "strengthened", "structured", "supervised", "supported", "tested",
    "trained", "transformed", "tuned", "unified", "upgraded", "wrote",
}

WEAK_STARTERS_RE = re.compile(
    r"^(?:responsible for|worked on|helped with|helped to|assisted in|assisted with|tasked with|duties included)\b",
    re.IGNORECASE,
)

BULLET_PREFIX_RE = re.compile(r"^\s*(?:[-•*▪‣–—]|(?:\d{1,2}[.)]))\s+")

# Matches numbers/metrics like 34%, 4M+, $120k, 85ms, 2.5x, 10+ — while ignoring standalone 4-digit years (1990-2099).
METRIC_RE = re.compile(
    r"(?:\$\s*\d[\d,.]*\s*[kKmMbB]?|\b\d+(?:\.\d+)?\s*%|\b\d+(?:\.\d+)?\s*(?:x|ms|s|sec|secs|mins|hrs|GB|MB|KB|TB|rps|qps|k|K|M|B)\b|\b\d{1,3}(?:,\d{3})+\+?|\b(?!19\d\d\b|20\d\d\b)\d+\+)",
    re.IGNORECASE,
)

DATE_RANGE_RE = re.compile(
    r"\b(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|(?:19|20)\d{2})\s*(?:[-–—]|to)\s*(?:Present|Current|Now|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|(?:19|20)\d{2})\b",
    re.IGNORECASE,
)

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LINK_OR_PHONE_RE = re.compile(
    r"(?:https?://|github\.com|linkedin\.com|(?:\+?\d[\d\s\-()]{8,}\d))",
    re.IGNORECASE,
)

SECTION_PATTERNS = {
    "experience": re.compile(r"^\s*(?:work\s+)?(?:experience|employment(?:\s+history)?|career\s+history)\s*:?\s*$", re.IGNORECASE),
    "skills": re.compile(r"^\s*(?:technical\s+)?(?:skills|technologies|tech\s+stack|core\s+competencies)\s*:?\s*$", re.IGNORECASE),
    "education": re.compile(r"^\s*(?:education|academic(?:\s+background)?|qualifications)\s*:?\s*$", re.IGNORECASE),
    "projects": re.compile(r"^\s*(?:selected\s+|key\s+)?projects\s*:?\s*$", re.IGNORECASE),
    "summary": re.compile(r"^\s*(?:summary|profile|about(?:\s+me)?|objective)\s*:?\s*$", re.IGNORECASE),
}

SPACED_LETTERS_RE = re.compile(r"(?:\b[A-Za-z]\s){4,}[A-Za-z]\b")
CID_ARTIFACT_RE = re.compile(r"\(cid:\d+\)", re.IGNORECASE)


def _extract_bullets_and_lines(lines: list[str]) -> tuple[list[str], list[str]]:
    """Return explicit bullet lines and clean non-empty lines."""
    bullets: list[str] = []
    non_empty: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        non_empty.append(stripped)
        if BULLET_PREFIX_RE.match(line):
            cleaned = BULLET_PREFIX_RE.sub("", line).strip()
            if cleaned:
                bullets.append(cleaned)
    return bullets, non_empty


def _score_impact(bullets: list[str], non_empty_lines: list[str]) -> tuple[int, dict]:
    """Score quantified metrics and strong action verbs (0-30)."""
    # Fall back to sentence-like lines if the PDF didn't preserve bullet characters
    candidate_lines = bullets if bullets else [
        ln for ln in non_empty_lines
        if len(ln.split()) >= 5 and not any(p.match(ln) for p in SECTION_PATTERNS.values())
    ]

    if not candidate_lines:
        return 0, {
            "bullet_count": 0,
            "quantified_bullets": 0,
            "strong_verb_bullets": 0,
            "note": "No accomplishment bullets detected.",
        }

    quantified_count = sum(1 for b in candidate_lines if METRIC_RE.search(b))
    strong_verb_count = 0
    weak_count = 0
    for b in candidate_lines:
        if WEAK_STARTERS_RE.match(b):
            weak_count += 1
            continue
        first_word = re.sub(r"^[^A-Za-z]+", "", b.split()[0]).lower() if b.split() else ""
        if first_word in STRONG_ACTION_VERBS:
            strong_verb_count += 1

    total = len(candidate_lines)
    quant_ratio = quantified_count / total
    verb_ratio = strong_verb_count / total

    # Up to 18 pts for quantified impact (60%+ quantified earns full 18)
    quant_pts = min(18, round(18 * min(1.0, quant_ratio / 0.6)))
    # Up to 12 pts for action verbs (75%+ strong verbs earns full 12), minus weak starter penalty
    verb_pts = max(0, min(12, round(12 * min(1.0, verb_ratio / 0.75)) - weak_count * 2))

    # Slight dampening if the resume has fewer than 3 bullet points overall
    if total < 3:
        quant_pts = round(quant_pts * (total / 3))
        verb_pts = round(verb_pts * (total / 3))

    score = max(0, min(30, quant_pts + verb_pts))
    return score, {
        "bullet_count": len(bullets),
        "quantified_bullets": quantified_count,
        "strong_verb_bullets": strong_verb_count,
        "note": f"{quantified_count}/{total} lines quantified; {strong_verb_count}/{total} start with strong action verbs.",
    }


def _score_structure(resume_text: str, non_empty_lines: list[str]) -> tuple[int, dict]:
    """Score contact info, core sections, and word-count balance (0-25)."""
    lower_text = resume_text.lower()

    has_email = bool(EMAIL_RE.search(resume_text))
    has_link_or_phone = bool(LINK_OR_PHONE_RE.search(resume_text))
    contact_pts = (3 if has_email else 0) + (2 if has_link_or_phone else 0)

    has_exp = any(SECTION_PATTERNS["experience"].match(ln) for ln in non_empty_lines) or "experience" in lower_text
    has_skills = any(SECTION_PATTERNS["skills"].match(ln) for ln in non_empty_lines) or "skills" in lower_text
    has_edu = any(SECTION_PATTERNS["education"].match(ln) for ln in non_empty_lines) or "education" in lower_text
    has_proj_or_sum = (
        any(SECTION_PATTERNS["projects"].match(ln) or SECTION_PATTERNS["summary"].match(ln) for ln in non_empty_lines)
        or "projects" in lower_text
        or "summary" in lower_text
    )

    section_pts = (
        (5 if has_exp else 0)
        + (4 if has_skills else 0)
        + (3 if has_edu else 0)
        + (2 if has_proj_or_sum else 0)
    )

    word_count = len(resume_text.split())
    if 220 <= word_count <= 950:
        length_pts = 6
    elif 140 <= word_count < 220:
        length_pts = 4
    elif 950 < word_count <= 1300:
        length_pts = 4
    elif 80 <= word_count < 140 or 1300 < word_count <= 1700:
        length_pts = 2
    else:
        length_pts = 1 if word_count > 20 else 0

    missing_sections = [
        name for name, present in (
            ("Experience", has_exp),
            ("Skills", has_skills),
            ("Education", has_edu),
            ("Projects/Summary", has_proj_or_sum),
        )
        if not present
    ]
    note_parts = [f"{word_count} words"]
    if not has_email:
        note_parts.append("missing email")
    if missing_sections:
        note_parts.append("missing " + ", ".join(missing_sections))
    else:
        note_parts.append("all core sections present")

    score = max(0, min(25, contact_pts + section_pts + length_pts))
    return score, {
        "word_count": word_count,
        "has_email": has_email,
        "missing_sections": missing_sections,
        "note": "; ".join(note_parts) + ".",
    }


def _score_skills(resume_text: str, non_empty_lines: list[str]) -> tuple[int, dict]:
    """Score recognized skill breadth and evidence in experience/project lines (0-20)."""
    skills_found = extract_skills(resume_text)
    skill_count = len(skills_found)

    # Filter out lines inside a dedicated Skills section to check contextual backing
    narrative_lines: list[str] = []
    in_skills_section = False
    for ln in non_empty_lines:
        if SECTION_PATTERNS["skills"].match(ln):
            in_skills_section = True
            continue
        if any(p.match(ln) for key, p in SECTION_PATTERNS.items() if key != "skills"):
            in_skills_section = False
        if not in_skills_section:
            narrative_lines.append(ln)

    narrative_text = "\n".join(narrative_lines)
    backed_skills = extract_skills(narrative_text)

    breadth_pts = min(12, round(12 * min(1.0, skill_count / 8)))
    evidence_pts = min(8, round(8 * min(1.0, len(backed_skills) / 4))) if skill_count > 0 else 0

    score = max(0, min(20, breadth_pts + evidence_pts))
    return score, {
        "skills_detected": sorted(skills_found),
        "skills_backed_in_narrative": sorted(backed_skills),
        "note": f"{skill_count} taxonomy skills detected; {len(backed_skills)} evidenced in experience/projects.",
    }


def _score_parseability(resume_text: str, bullets: list[str], non_empty_lines: list[str]) -> tuple[int, dict]:
    """Score ATS & PDF text parseability (0-25)."""
    issues: list[str] = []

    # 1. Text cleanliness & encoding integrity (8 pts)
    cid_hits = len(CID_ARTIFACT_RE.findall(resume_text))
    spaced_hits = len(SPACED_LETTERS_RE.findall(resume_text))
    replacement_hits = resume_text.count("\ufffd")
    total_chars = max(1, len(resume_text))
    non_ascii_ratio = sum(1 for ch in resume_text if ord(ch) > 127) / total_chars

    clean_pts = 8
    if cid_hits > 0 or replacement_hits > 0:
        clean_pts -= min(6, cid_hits * 2 + replacement_hits * 2)
        issues.append("garbled/CID glyph artifacts in PDF text")
    if spaced_hits > 0:
        clean_pts -= min(4, spaced_hits * 2)
        issues.append("split-character spacing detected")
    if non_ascii_ratio > 0.08:
        clean_pts -= 2
        issues.append("high non-ASCII symbol ratio")
    clean_pts = max(0, clean_pts)

    # 2. Standalone standard headings (7 pts)
    standalone_headings = sum(
        1 for key in ("experience", "skills", "education", "projects", "summary")
        if any(SECTION_PATTERNS[key].match(ln) for ln in non_empty_lines)
    )
    heading_pts = min(7, round(7 * min(1.0, standalone_headings / 4)))
    if standalone_headings < 3:
        issues.append(f"only {standalone_headings} standalone standard headings")

    # 3. Layout & line-wrapping sanity (5 pts)
    if not non_empty_lines:
        layout_pts = 0
        issues.append("no readable lines")
    else:
        tiny_lines = sum(1 for ln in non_empty_lines if len(ln) <= 3)
        overlong_lines = sum(1 for ln in non_empty_lines if len(ln) > 220)
        tiny_ratio = tiny_lines / len(non_empty_lines)
        layout_pts = 5
        if tiny_ratio > 0.25:
            layout_pts -= 3
            issues.append("fragmented multi-column/table lines")
        if overlong_lines > 2:
            layout_pts -= 2
            issues.append("unbroken wall-of-text paragraphs")
        layout_pts = max(0, layout_pts)

    # 4. Parseable bullet structure & timeline dates (5 pts)
    has_bullets = len(bullets) >= 3
    date_ranges = len(DATE_RANGE_RE.findall(resume_text))
    structure_pts = (3 if has_bullets else (1 if bullets else 0)) + (2 if date_ranges >= 1 else 0)
    if not has_bullets:
        issues.append("few parseable bullet points")
    if date_ranges == 0:
        issues.append("no standard date ranges (e.g. 2021 - 2024)")

    score = max(0, min(25, clean_pts + heading_pts + layout_pts + structure_pts))
    note = (
        "Clean text extraction, standard headings, and parseable layout."
        if not issues
        else "Parseability flags: " + "; ".join(issues) + "."
    )
    return score, {
        "standalone_headings": standalone_headings,
        "date_ranges_found": date_ranges,
        "issues": issues,
        "note": note,
    }


def evaluate_resume_rubric(resume_text: str) -> dict:
    """Compute a deterministic 0-100 resume score with category breakdown."""
    text = (resume_text or "").strip()
    lines = text.splitlines()
    bullets, non_empty_lines = _extract_bullets_and_lines(lines)

    impact_score, impact_meta = _score_impact(bullets, non_empty_lines)
    structure_score, structure_meta = _score_structure(text, non_empty_lines)
    skills_score, skills_meta = _score_skills(text, non_empty_lines)
    parseability_score, parseability_meta = _score_parseability(text, bullets, non_empty_lines)

    overall_score = max(
        0,
        min(100, impact_score + structure_score + skills_score + parseability_score),
    )

    breakdown = [
        {
            "key": "impact",
            "label": "Impact & Action",
            "score": impact_score,
            "max": 30,
            "note": impact_meta["note"],
        },
        {
            "key": "structure",
            "label": "Structure & Completeness",
            "score": structure_score,
            "max": 25,
            "note": structure_meta["note"],
        },
        {
            "key": "skills",
            "label": "Skills Evidence",
            "score": skills_score,
            "max": 20,
            "note": skills_meta["note"],
        },
        {
            "key": "parseability",
            "label": "Parseability (ATS)",
            "score": parseability_score,
            "max": 25,
            "note": parseability_meta["note"],
        },
    ]

    return {
        "overall_score": overall_score,
        "breakdown": breakdown,
        "metrics": {
            "impact": impact_meta,
            "structure": structure_meta,
            "skills": skills_meta,
            "parseability": parseability_meta,
        },
    }
