# Name: Harshal
# Roll Number / ERP: RU-25-10559
# Unit: Unit 1
# Question: Q 1.2 - Text Forensics & Password Policy Auditor

"""Text forensics analyzer and 5-rule password policy auditor."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PUNCTUATION_CHARS = ".,!?;:\"'()[]{}<>"


def count_sentences(paragraph: str) -> int:
    """Count sentences using terminal punctuation (. ! ?) at token boundaries."""
    stripped = paragraph.strip()
    if not stripped:
        return 0

    sentences = 0
    for raw_token in stripped.split():
        cleaned = raw_token.rstrip("\"'”’)]}>")
        if cleaned and cleaned[-1] in ".!?":
            sentences += 1

    return sentences if sentences > 0 else 1


def character_breakdown(paragraph: str) -> dict[str, int]:
    """Return counts of uppercase, lowercase, digits, spaces, and special symbols."""
    stats = {
        "total": len(paragraph),
        "uppercase": 0,
        "lowercase": 0,
        "digits": 0,
        "spaces": 0,
        "special_symbols": 0,
    }
    for ch in paragraph:
        if ch.isupper():
            stats["uppercase"] += 1
        elif ch.islower():
            stats["lowercase"] += 1
        elif ch.isdigit():
            stats["digits"] += 1
        elif ch.isspace():
            stats["spaces"] += 1
        else:
            stats["special_symbols"] += 1
    return stats


def mask_email_token(token: str) -> str:
    """Mask the local part of an email address using string slicing."""
    at_idx = token.find("@")
    if at_idx <= 0 or "." not in token[at_idx + 1 :]:
        return token

    local_part = token[:at_idx]
    domain_part = token[at_idx:]
    if len(local_part) <= 2:
        masked_local = local_part[0] + "*" * max(1, len(local_part) - 1)
    else:
        masked_local = local_part[:2] + "*" * (len(local_part) - 2)
    return masked_local + domain_part


def mask_phone_token(token: str) -> str:
    """Mask phone-number tokens while preserving the last 4 digits via slicing."""
    digits_only = "".join(ch for ch in token if ch.isdigit())
    if len(digits_only) < 7 or "@" in token:
        return token

    # Preserve non-digit formatting characters while masking all but last 4 digits.
    digits_to_mask = len(digits_only) - 4
    masked_chars: list[str] = []
    masked_so_far = 0
    for ch in token:
        if ch.isdigit() and masked_so_far < digits_to_mask:
            masked_chars.append("*")
            masked_so_far += 1
        else:
            masked_chars.append(ch)
    return "".join(masked_chars)


def mask_sensitive_data(paragraph: str) -> str:
    """Mask email addresses and phone numbers across whitespace-delimited tokens."""
    masked_tokens: list[str] = []
    for raw_token in paragraph.split():
        leading = ""
        trailing = ""
        core = raw_token

        while core and core[0] in PUNCTUATION_CHARS:
            leading += core[0]
            core = core[1:]
        while core and core[-1] in PUNCTUATION_CHARS:
            trailing = core[-1] + trailing
            core = core[:-1]

        if "@" in core and "." in core:
            core = mask_email_token(core)
        elif sum(1 for ch in core if ch.isdigit()) >= 7 and all(
            ch.isdigit() or ch in "+-()." for ch in core
        ):
            core = mask_phone_token(core)

        masked_tokens.append(leading + core + trailing)
    return " ".join(masked_tokens)


def analyze_paragraph(paragraph: str) -> None:
    """Print detailed text forensics report using string slicing and string methods."""
    words = paragraph.split()
    sentence_count = count_sentences(paragraph)
    char_stats = character_breakdown(paragraph)

    palindromes: list[str] = []
    reversed_words: list[str] = []

    for raw_word in words:
        cleaned = raw_word.strip(PUNCTUATION_CHARS)
        if not cleaned:
            continue
        reversed_words.append(cleaned[::-1])
        lowered = cleaned.lower()
        if len(lowered) >= 2 and lowered.isalnum() and lowered == lowered[::-1]:
            if cleaned not in palindromes:
                palindromes.append(cleaned)

    masked_preview = mask_sensitive_data(paragraph)

    print("\n" + "=" * 62)
    print("                    TEXT FORENSICS REPORT")
    print("=" * 62)
    print(f"Word Count             : {len(words)}")
    print(f"Sentence Count         : {sentence_count}")
    print(f"Total Characters       : {char_stats['total']}")
    print("Character Breakdown    :")
    print(f"  - Uppercase Letters  : {char_stats['uppercase']}")
    print(f"  - Lowercase Letters  : {char_stats['lowercase']}")
    print(f"  - Digits             : {char_stats['digits']}")
    print(f"  - Spaces             : {char_stats['spaces']}")
    print(f"  - Special Symbols    : {char_stats['special_symbols']}")
    print(
        "Palindrome Words (>=2) : "
        + (", ".join(palindromes) if palindromes else "None found")
    )
    print("Reversed Words         : " + " ".join(reversed_words))
    print(f"Masked Preview         : {masked_preview}")


def audit_password(password: str) -> None:
    """Evaluate password against 5 security rules and print strength score."""
    has_min_length = len(password) >= 10
    has_mixed_case = any(ch.isupper() for ch in password) and any(
        ch.islower() for ch in password
    )
    has_digit = any(ch.isdigit() for ch in password)
    has_symbol = any(not ch.isalnum() and not ch.isspace() for ch in password)
    has_no_spaces = not any(ch.isspace() for ch in password) and len(password) > 0

    rules = [
        ("Minimum length >= 10 characters", has_min_length),
        ("Contains both uppercase and lowercase", has_mixed_case),
        ("Contains at least one digit (0-9)", has_digit),
        ("Contains at least one special symbol", has_symbol),
        ("Contains no whitespace characters", has_no_spaces),
    ]

    score = sum(1 for _, passed in rules if passed)
    ratings = {
        0: "Critical",
        1: "Very Weak",
        2: "Weak",
        3: "Moderate",
        4: "Strong",
        5: "Very Strong",
    }

    print("\n" + "=" * 62)
    print("                  PASSWORD POLICY AUDIT REPORT")
    print("=" * 62)
    for idx, (desc, passed) in enumerate(rules, start=1):
        status = "PASS" if passed else "FAIL"
        print(f"  Rule {idx}: [{status}] {desc}")
    print("-" * 62)
    print(f"Strength Score : {score}/5 ({ratings[score]})")
    print("=" * 62)


def main() -> None:
    """Prompt user for paragraph and candidate password and run both analyses."""
    print("=== Text Forensics & Password Policy Auditor ===")
    while True:
        paragraph = input("Enter a multi-word paragraph:\n> ").strip()
        if paragraph:
            break
        print("Paragraph cannot be empty. Please enter valid text.")

    while True:
        password = input("Enter a candidate password to audit:\n> ")
        if password != "":
            break
        print("Password cannot be empty. Please try again.")

    analyze_paragraph(paragraph)
    audit_password(password)


if __name__ == "__main__":
    main()
