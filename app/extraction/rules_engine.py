
import re
import hashlib

from app.schemas.ingestion import ClaimProposal, EvidenceSource


# ============================================================
# 1. REGEX PATTERNS
# ============================================================

MONTHS_PATTERN = (
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|"
    r"Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?"
)

DATE_TOKEN = (
    rf"(?:{MONTHS_PATTERN}\s+\d{{4}}|"
    r"\d{1,2}/\d{4}|\d{4})"
)

DATE_RANGE_RE = re.compile(
    rf"(?P<start>{DATE_TOKEN})\s*"
    rf"(?:-|–|—|to|through)\s*"
    rf"(?P<end>Present|Current|{DATE_TOKEN})",
    re.I
)

SINGLE_DATE_RE = re.compile(
    rf"\b(?:{MONTHS_PATTERN})\s+\d{{4}}\b",
    re.I
)

EMAIL_RE = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.I
)

# Candidate phone must contain 10-13 digits.
PHONE_RE = re.compile(
    r"(?<!\d)\+?\d(?:[\d\s().-]*\d)?(?!\d)"
)

PHONE_DIGITS_RE = re.compile(r"\d")

CGPA_RE = re.compile(
    r"\b(?:CGPA|GPA)\s*[:=-]?\s*(\d(?:\.\d{1,2})?)"
    r"|\b(\d(?:\.\d{1,2})?)\s*(?:CGPA|GPA)\b",
    re.I
)

INSTITUTION_RE = re.compile(
    r"\b(?:INSTITUTE|UNIVERSITY|COLLEGE|SCHOOL)\b",
    re.I
)

ROLE_WORDS = re.compile(
    r"\b(?:Chief|Director|Head|Vice President|VP|President|"
    r"Manager|Lead|Principal|Executive Director|"
    r"General Manager|Intern|Trainee|Engineer|Analyst|"
    r"Developer|Consultant|Scientist)\b",
    re.I
)

SENIOR_TITLE_RE = re.compile(
    r"(?im)^\s*((?:Chief|Global|Senior|Sr\.?|VP|Vice President|"
    r"Director|Head|Executive Director|General Manager|"
    r"Managing Director|President|Principal|Lead)"
    r"\b[^\n|]{0,90})"
)

# Company name followed by a location.
ORG_RE = re.compile(
    r"^\s*([A-Z][A-Za-z0-9&.' -]{1,65}?)"
    r"\s*[-–—]\s*"
    r"([A-Za-z .]+?)(?:,\s*India)?\s*$",
    re.I
)

PROJECT_KEYWORDS = re.compile(
    r"\b(?:project|developed|implemented|designed|"
    r"built|created|classification|prediction|"
    r"detection|chatbot|attendance system|"
    r"text.to.speech)\b",
    re.I
)

SKILLS = [
    "Python",
    "Java",
    "HTML/CSS",
    "Power BI",
    "Machine Learning",
    "SQL",
    "PostgreSQL",
    "TensorFlow",
    "Keras",
    "OpenCV",
    "spaCy",
    "NLTK",
    "Deep Learning",
    "NLP",
    "Data Analysis",
    "Artificial Intelligence",
    "JavaScript",
    "C++",
    "C"
]


# ============================================================
# 2. DATE NORMALIZATION
# ============================================================

MONTHS = {
    name.lower(): index
    for index, name in enumerate(
        [
            "January", "February", "March", "April",
            "May", "June", "July", "August",
            "September", "October", "November",
            "December"
        ],
        1
    )
}


def normalize_date(value):

    value = value.strip()

    if value.lower() in {"present", "current"}:
        return "Present"

    if re.fullmatch(r"\d{4}", value):
        return value

    if re.fullmatch(r"\d{1,2}/\d{4}", value):
        month, year = value.split("/")
        return f"{year}-{int(month):02d}"

    match = re.match(r"([A-Za-z]+)\s+(\d{4})", value)

    if match:

        month_name = match.group(1)[:3].lower()

        month_number = next(
            (
                number
                for name, number in MONTHS.items()
                if name.startswith(month_name)
            ),
            None
        )

        if month_number:
            return f"{match.group(2)}-{month_number:02d}"

    return value


# ============================================================
# 3. SOURCE POSITION HELPERS
# ============================================================

def get_line_bounds(text, position):

    start = text.rfind("\n", 0, position) + 1

    end = text.find("\n", position)

    if end == -1:
        end = len(text)

    return start, end


def get_nonempty_lines(text):

    lines = []

    offset = 0

    for line in text.splitlines(keepends=True):

        content = line.rstrip("\r\n")

        if content.strip():

            lines.append({
                "text": content,
                "start": offset,
                "end": offset + len(content)
            })

        offset += len(line)

    return lines


# ============================================================
# 4. CLAIM CREATION
# ============================================================

def create_claim(
    kind,
    text,
    document_id,
    start,
    end,
    **kwargs
):

    if start < 0 or end > len(text) or end <= start:
        return None

    quote = text[start:end]

    if not quote.strip():
        return None

    claim_id = hashlib.sha256(
        (
            f"{document_id}|{kind}|"
            f"{start}|{end}|{quote}"
        ).encode("utf-8")
    ).hexdigest()[:20]

    return ClaimProposal(
        claim_id=claim_id,
        type=kind,
        statement=quote.strip(),
        source=EvidenceSource(
            document_id=document_id,
            span_start=start,
            span_end=end,
            quote=quote
        ),
        **kwargs
    )


def add_claim(
    claims,
    kind,
    text,
    document_id,
    start,
    end,
    **kwargs
):

    for existing in claims:

        if (
            existing.type == kind
            and existing.source.span_start == start
            and existing.source.span_end == end
        ):
            return

    claim = create_claim(
        kind,
        text,
        document_id,
        start,
        end,
        **kwargs
    )

    if claim is not None:
        claims.append(claim)


# ============================================================
# 5. EDUCATION EXTRACTION
# ============================================================

def extract_education(text, document_id, claims):

    lines = get_nonempty_lines(text)

    for index, item in enumerate(lines):

        institution = item["text"].strip()

        if not INSTITUTION_RE.search(institution):
            continue

        nearby_lines = lines[index:index + 5]

        nearby_text = "\n".join(
            line["text"] for line in nearby_lines
        )

        date_match = DATE_RANGE_RE.search(nearby_text)

        start_date = None
        end_date = None

        if date_match:

            start_date = normalize_date(
                date_match.group("start")
            )

            end_date = normalize_date(
                date_match.group("end")
            )

        # Evidence remains the exact institution line.
        add_claim(
            claims,
            "education",
            text,
            document_id,
            item["start"],
            item["end"],
            org=institution,
            start_date=start_date,
            end_date=end_date,
            confidence="medium"
        )

        # Extract academic metric separately.
        cgpa_match = CGPA_RE.search(nearby_text)

        if cgpa_match:

            metric = (
                cgpa_match.group(1)
                or cgpa_match.group(2)
            )

            metric_line = next(
                (
                    line
                    for line in nearby_lines
                    if CGPA_RE.search(line["text"])
                ),
                None
            )

            if metric_line:

                add_claim(
                    claims,
                    "achievement",
                    text,
                    document_id,
                    metric_line["start"],
                    metric_line["end"],
                    confidence="high"
                )


# ============================================================
# 6. EXPERIENCE / INTERNSHIP EXTRACTION
# ============================================================

def extract_experience(text, document_id, claims):

    lines = get_nonempty_lines(text)

    for index, item in enumerate(lines):

        line = item["text"].strip()

        org_match = ORG_RE.match(line)

        if not org_match:
            continue

        org = org_match.group(1).strip()

        # Avoid interpreting generic section headings
        # as organizations.
        if org.lower() in {
            "experience",
            "work experience",
            "professional experience",
            "internship",
            "internships",
            "education",
            "projects"
        }:
            continue

        nearby_lines = lines[index:index + 5]

        nearby_text = "\n".join(
            x["text"] for x in nearby_lines
        )

        date_match = DATE_RANGE_RE.search(nearby_text)

        single_date = None

        if not date_match:
            single_date = SINGLE_DATE_RE.search(nearby_text)

        start_date = None
        end_date = None

        if date_match:

            start_date = normalize_date(
                date_match.group("start")
            )

            end_date = normalize_date(
                date_match.group("end")
            )

        elif single_date:

            start_date = normalize_date(
                single_date.group()
            )

        add_claim(
            claims,
            "role",
            text,
            document_id,
            item["start"],
            item["end"],
            org=org,
            title=None,
            start_date=start_date,
            end_date=end_date,
            confidence="medium"
        )


# ============================================================
# 7. SENIOR TITLE EXTRACTION
# ============================================================

def extract_senior_roles(text, document_id, claims):

    for match in SENIOR_TITLE_RE.finditer(text):

        start, end = get_line_bounds(
            text,
            match.start()
        )

        add_claim(
            claims,
            "role",
            text,
            document_id,
            start,
            end,
            title=match.group(1).strip(),
            confidence="medium"
        )


# ============================================================
# 8. PROJECT EXTRACTION
# ============================================================

def extract_projects(text, document_id, claims):

    lines = get_nonempty_lines(text)

    for item in lines:

        line = item["text"].strip()

        if not PROJECT_KEYWORDS.search(line):
            continue

        # Use an existing supported schema type.
        # "project" is NOT a valid ClaimProposal type.
        add_claim(
            claims,
            "achievement",
            text,
            document_id,
            item["start"],
            item["end"],
            confidence="medium"
        )


# ============================================================
# 9. SKILL EXTRACTION
# ============================================================

def extract_skills(text, document_id, claims):

    for skill in SKILLS:

        pattern = re.compile(
            rf"(?<![A-Za-z0-9])"
            rf"{re.escape(skill)}"
            rf"(?![A-Za-z0-9])",
            re.I
        )

        for match in pattern.finditer(text):

            add_claim(
                claims,
                "skill",
                text,
                document_id,
                match.start(),
                match.end(),
                confidence="high"
            )


# ============================================================
# 10. MAIN RULE EXTRACTION
# ============================================================

def extract_rules(text: str, document_id: str):

    claims = []

    extract_education(
        text,
        document_id,
        claims
    )

    extract_experience(
        text,
        document_id,
        claims
    )

    extract_senior_roles(
        text,
        document_id,
        claims
    )

    extract_projects(
        text,
        document_id,
        claims
    )

    extract_skills(
        text,
        document_id,
        claims
    )

    # Stable ordering makes repeated extraction deterministic.
    claims.sort(
        key=lambda claim: (
            claim.source.span_start,
            claim.source.span_end,
            claim.type
        )
    )

    return claims


# ============================================================
# 11. CONTACT EXTRACTION
# ============================================================

def extract_contacts(text):

    emails = list(
        dict.fromkeys(
            EMAIL_RE.findall(text)
        )
    )

    phones = []

    for match in PHONE_RE.finditer(text):

        candidate = match.group().strip()

        digits = "".join(
            PHONE_DIGITS_RE.findall(candidate)
        )

        # India mobile numbers: 10 digits, optionally
        # preceded by country code 91.
        if len(digits) == 12 and digits.startswith("91"):
            valid = digits[2] in "6789"

        elif len(digits) == 10:
            valid = digits[0] in "6789"

        else:
            valid = False

        # Reject date-like and decimal-like candidates.
        if re.search(r"\d{4}\s*[-–—]\s*\d{4}", candidate):
            valid = False

        if valid and candidate not in phones:
            phones.append(candidate)

    return {
        "emails": emails,
        "phones": phones
    }
