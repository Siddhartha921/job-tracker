# applications/matching.py

import re

# Common words that don't describe skills
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "is", "it", "of", "on", "or", "our", "that", "the", "to",
    "we", "will", "with", "you", "your",
}

# Starts with a letter, then letters, digits, "+" or "#" (keeps c++ and c#)
TOKEN_PATTERN = re.compile(r"[a-z][a-z0-9+#]*")


def extract_keywords(text):
    words = TOKEN_PATTERN.findall(text.lower())
    return {word for word in words if word not in STOP_WORDS and len(word) > 1}


def match_resume(resume_text, job_description):
    job_keywords = extract_keywords(job_description)
    resume_keywords = extract_keywords(resume_text)

    if not job_keywords:
        return {"match_percent": 0.0, "matched": [], "missing": []}

    matched = job_keywords & resume_keywords
    missing = job_keywords - resume_keywords

    match_percent = round(len(matched) / len(job_keywords) * 100, 1)

    return {
        "match_percent": match_percent,
        "matched": sorted(matched),
        "missing": sorted(missing),
    }