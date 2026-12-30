import re
from typing import Optional

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import CHUNK_OVERLAP, CHUNK_SIZE

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        "",
    ],
)

SECTION_HEADINGS: list[tuple[str, re.Pattern]] = [
    ("Summary", re.compile(r"^(?:professional\s+)?(?:summary|profile|about(?:\s+me)?|objective)\s*:?$", re.IGNORECASE)),
    ("Experience", re.compile(r"^(?:work\s+|professional\s+)?(?:experience|employment(?:\s+history)?|career\s+history)\s*:?$", re.IGNORECASE)),
    ("Projects", re.compile(r"^(?:selected\s+|key\s+|personal\s+)?projects\s*:?$", re.IGNORECASE)),
    ("Skills", re.compile(r"^(?:technical\s+|core\s+)?(?:skills|technologies|tech\s+stack|competencies|tools)\s*:?$", re.IGNORECASE)),
    ("Education", re.compile(r"^(?:education|academic(?:\s+background)?|qualifications)\s*:?$", re.IGNORECASE)),
    ("Certifications", re.compile(r"^(?:certifications?|licenses?|credentials?)\s*:?$", re.IGNORECASE)),
    ("Awards", re.compile(r"^(?:awards?|honors?|achievements?|accomplishments?)\s*:?$", re.IGNORECASE)),
    ("Publications", re.compile(r"^(?:publications?|papers?|research)\s*:?$", re.IGNORECASE)),
    ("Leadership", re.compile(r"^(?:leadership|volunteering|community|extracurriculars?)\s*:?$", re.IGNORECASE)),
]

BULLET_RE = re.compile(r"^\s*(?:[-•*▪‣–—]|(?:\d{1,2}[.)]))\s+")
DATE_RANGE_RE = re.compile(
    r"(?:\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\b(?:19|20)\d{2})\s*(?:[-–—]|to)\s*(?:Present|Current|Now|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|(?:19|20)\d{2})\b",
    re.IGNORECASE,
)
ROLE_SECTIONS = {"Experience", "Projects", "Leadership", "Education"}
MAX_CHILD_CHARS = 420


def _detect_section(line: str) -> Optional[str]:
    """Return canonical section name if line is a standalone section header."""
    cleaned = re.sub(r"^[\s\-_=#*]+|[\s\-_=#*]+$", "", line.strip())
    if not cleaned or len(cleaned) > 48 or BULLET_RE.match(line):
        return None
    for name, pattern in SECTION_HEADINGS:
        if pattern.match(cleaned):
            return name
    return None


def _looks_like_role_header(line: str, next_line: Optional[str] = None) -> bool:
    """Detect company/role, project title, or degree header lines inside a section."""
    stripped = line.strip()
    if not stripped or BULLET_RE.match(line):
        return False
    words = stripped.split()
    if len(words) > 16:
        return False
    if DATE_RANGE_RE.search(stripped):
        return True
    if any(sep in stripped for sep in (" — ", " – ", " | ", " @ ")) and not stripped.endswith("."):
        return True
    if next_line and BULLET_RE.match(next_line) and not stripped.endswith("."):
        return True
    return False


def _split_into_sections(text: str) -> list[tuple[str, list[str]]]:
    """Split raw resume lines into ordered (section_name, lines) blocks."""
    sections: list[tuple[str, list[str]]] = []
    current_section = "Profile"
    current_lines: list[str] = []

    for raw_line in text.splitlines():
        detected = _detect_section(raw_line)
        if detected:
            if any(ln.strip() for ln in current_lines):
                sections.append((current_section, current_lines))
            current_section = detected
            current_lines = []
        else:
            current_lines.append(raw_line)

    if any(ln.strip() for ln in current_lines):
        sections.append((current_section, current_lines))

    return sections


def _split_role_blocks(section: str, lines: list[str]) -> list[tuple[Optional[str], list[str]]]:
    """Group lines inside a section into (role_header, body_lines) parent blocks."""
    clean_lines = [ln.strip() for ln in lines if ln.strip()]
    if not clean_lines:
        return []

    if section not in ROLE_SECTIONS:
        return [(None, clean_lines)]

    blocks: list[tuple[Optional[str], list[str]]] = []
    current_header: Optional[str] = None
    current_body: list[str] = []

    i = 0
    while i < len(clean_lines):
        line = clean_lines[i]
        next_line = clean_lines[i + 1] if i + 1 < len(clean_lines) else None

        if _looks_like_role_header(line, next_line):
            # Flush previous block if it already accumulated body content
            if current_header is not None or current_body:
                # Handle two-line headers (e.g., Company on line 1, Title + Dates on line 2)
                if current_header is not None and not current_body and DATE_RANGE_RE.search(line):
                    current_header = f"{current_header} — {line}"
                    i += 1
                    continue
                blocks.append((current_header, current_body))
            current_header = line
            current_body = []
        else:
            current_body.append(line)
        i += 1

    if current_header is not None or current_body:
        blocks.append((current_header, current_body))

    return blocks


def _format_context_header(section: str, role_header: Optional[str]) -> str:
    if role_header:
        return f"[Section: {section} | Role: {role_header}]"
    return f"[Section: {section}]"


def _group_bullets_into_children(body_lines: list[str]) -> list[str]:
    """
    Create granular child text units (1-2 bullets or short paragraph groups)
    for precise embedding retrieval, falling back to text_splitter for long prose.
    """
    if not body_lines:
        return []

    # Merge wrapped continuation lines onto their bullet
    merged_units: list[str] = []
    for line in body_lines:
        if BULLET_RE.match(line) or not merged_units:
            merged_units.append(line)
        elif BULLET_RE.match(merged_units[-1]) and not _looks_like_role_header(line):
            merged_units[-1] = f"{merged_units[-1]} {line}"
        else:
            merged_units.append(line)

    # Split any overly long prose unit
    expanded_units: list[str] = []
    for unit in merged_units:
        if len(unit) > MAX_CHILD_CHARS:
            expanded_units.extend(text_splitter.split_text(unit))
        else:
            expanded_units.append(unit)

    children: list[str] = []
    current_group: list[str] = []
    current_len = 0

    for unit in expanded_units:
        unit_len = len(unit)
        # Keep granular (max 2 bullets or <= MAX_CHILD_CHARS per child chunk)
        if current_group and (
            current_len + unit_len + 1 > MAX_CHILD_CHARS or len(current_group) >= 2
        ):
            children.append("\n".join(current_group))
            current_group = [unit]
            current_len = unit_len
        else:
            current_group.append(unit)
            current_len += unit_len + 1

    if current_group:
        children.append("\n".join(current_group))

    return children


def build_resume_chunks(text: str) -> list[dict]:
    """
    Parse resume into section-aware parent blocks and contextualized child chunks.

    Each returned item contains:
      - text: contextualized child text to embed & index
      - parent_id: stable parent block identifier
      - parent_text: full parent block (header + all bullets) passed to the LLM
      - section: detected section name
      - role_header: detected role/project title (or None)
      - raw_text: child snippet without header prefix
    """
    cleaned = (text or "").strip()
    if not cleaned:
        return []

    sections = _split_into_sections(cleaned)
    if not sections:
        sections = [("Profile", cleaned.splitlines())]

    records: list[dict] = []
    parent_counter = 0

    for section, sec_lines in sections:
        blocks = _split_role_blocks(section, sec_lines)
        for role_header, body_lines in blocks:
            parent_counter += 1
            header_tag = _format_context_header(section, role_header)

            body_text = "\n".join(body_lines).strip()
            if body_text:
                parent_text = f"{header_tag}\n{body_text}"
            else:
                parent_text = header_tag

            slug = re.sub(r"[^a-z0-9]+", "-", section.lower()).strip("-") or "section"
            parent_id = f"{slug}-{parent_counter}"

            child_bodies = _group_bullets_into_children(body_lines)
            if not child_bodies:
                records.append(
                    {
                        "text": parent_text,
                        "parent_id": parent_id,
                        "parent_text": parent_text,
                        "section": section,
                        "role_header": role_header,
                        "raw_text": role_header or body_text,
                    }
                )
                continue

            for child_body in child_bodies:
                records.append(
                    {
                        "text": f"{header_tag}\n{child_body}",
                        "parent_id": parent_id,
                        "parent_text": parent_text,
                        "section": section,
                        "role_header": role_header,
                        "raw_text": child_body,
                    }
                )

    return records


def chunk_text(text: str) -> list[str]:
    """Return contextualized child chunk strings for callers expecting list[str]."""
    return [record["text"] for record in build_resume_chunks(text)]
