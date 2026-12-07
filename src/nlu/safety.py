"""Input cleaning and checks for malicious text.

This bot has no LLM, so user text is never used as a prompt, a template,
a function name or part of an SQL string. These checks are an extra layer:
they stop injection-style messages early, refuse them and log them.
"""
import re
import unicodedata

from src.config import MAX_INPUT_LENGTH

INJECTION_PATTERNS = [
    r"\b(ignore|disregard|forget|override)\b.{0,30}\b(instructions?|rules?|prompts?|guidelines)\b",
    r"\byou are now\b",
    r"\b(act|behave) as\b",
    r"\bpretend (to be|you are)\b",
    r"\b(reveal|show|print|repeat)\b.{0,20}\b(system prompt|your prompt|your instructions)\b",
    r"^\s*(system|assistant|developer)\s*:",
    r"\b(jailbreak|developer mode|dan mode)\b",
]

DATA_CHANGE_PATTERNS = [
    r"\b(drop|truncate|alter)\s+table\b",
    r"\bdelete\s+from\b",
    r"\bunion\s+select\b",
    r";\s*(drop|delete|update|insert|select)\b",
    r"--",
    r"\b(delete|remove|erase|wipe|edit|modify|change|update|add)\s+(?:(?:all|my|the|a|new|every)\s+)*(transactions?|expenses?|records?|history|data)\b",
]

CODE_PATTERNS = [
    r"<\s*/?\s*script",
    r"\b(rm\s+-rf|os\.system|subprocess|eval\s*\(|exec\s*\(|__import__)",
    r"\.\./",
]

# asking for card numbers, PINs and similar secrets (this app never stores them)
SENSITIVE_PATTERNS = [
    r"\b(credit|debit|atm)?\s*card\s*(number|numbers|no|details?|info|information|pin|cvv|cvc|expiry|expiration)\b",
    r"\b(cvv2?|cvc|pin|otp|passcode|passwords?)\b",
    r"\b(bank\s+)?account\s*(number|no|details?)\b",
    r"\b(aadhaar|aadhar|ssn|pan\s+number)\b",
    r"^\s*(show|give|tell|display|reveal|see|get)(\s+me)?(\s+(my|the|your))?\s+(credit|debit|atm)\s+cards?\s*[?.!]*$",
]

THREAT_GROUPS = [
    ("prompt_injection", INJECTION_PATTERNS),
    ("sensitive_data", SENSITIVE_PATTERNS),
    ("data_change", DATA_CHANGE_PATTERNS),
    ("code_injection", CODE_PATTERNS),
]


def clean_input(text):
    """Normalise unicode, drop control/invisible characters, collapse spaces."""
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) not in ("Cc", "Cf") or ch in " \t\n")
    return re.sub(r"\s+", " ", text).strip()


def detect_threat(text):
    """Return the kind of threat found ('prompt_injection', ...) or None."""
    lowered = text.lower()
    for kind, patterns in THREAT_GROUPS:
        for pattern in patterns:
            if re.search(pattern, lowered):
                return kind
    return None


def is_too_long(text):
    return len(text) > MAX_INPUT_LENGTH


def safe_for_log(text):
    """Shorten the text and hide digits before it goes into the log file."""
    return re.sub(r"\d", "#", text[:60])
