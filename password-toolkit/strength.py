"""Password strength scoring: length, variety and common patterns."""
import re

COMMON = {
    "password", "123456", "123456789", "12345678", "12345", "qwerty", "abc123",
    "111111", "123123", "admin", "letmein", "welcome", "monkey", "dragon",
    "iloveyou", "sunshine", "princess", "football", "baseball", "master",
    "shadow", "superman", "trustno1", "passw0rd", "login", "secret", "mahalkita",
}
LEET = str.maketrans("@$!013457", "asioieast")
SEQUENCES = ("abcdefghijklmnopqrstuvwxyz", "0123456789",
             "qwertyuiop", "asdfghjkl", "zxcvbnm")


def _has_sequence(text):
    for seq in SEQUENCES:
        for s in (seq, seq[::-1]):
            if any(s[i:i + 3] in text for i in range(len(s) - 2)):
                return True
    return False


def analyze(password):
    """Return (score 0-100, label, list of suggestions)."""
    if not password:
        return 0, "Empty", ["Type a password to check it."]

    low = password.lower()
    normal = low.translate(LEET)
    tips = []

    classes = {
        "lowercase letters": r"[a-z]",
        "uppercase letters": r"[A-Z]",
        "numbers": r"\d",
        "symbols": r"[^A-Za-z0-9]",
    }
    missing = [name for name, rx in classes.items() if not re.search(rx, password)]
    score = min(len(password), 20) * 3 + (4 - len(missing)) * 10

    if len(password) < 12:
        tips.append("Use at least 12 characters; 16 or more is better.")
    if missing:
        tips.append("Add " + ", ".join(missing) + ".")
    if any(len(w) >= 5 and (w in low or w in normal) for w in COMMON):
        score -= 25
        tips.append("Remove common words and passwords, even with swaps like @ for a.")
    if _has_sequence(low):
        score -= 15
        tips.append("Avoid sequences such as abc, 321 or qwe.")
    if re.search(r"(.)\1\1", password) or re.search(r"(.{2,})\1", low):
        score -= 15
        tips.append("Avoid repeated characters or blocks (aaa, abab).")
    if re.search(r"(19|20)\d\d", password):
        score -= 10
        tips.append("Avoid years and birth dates.")

    if len(password) < 8:
        score = min(score, 35)
    if len(set(password)) < 5:
        score = min(score, 30)
    if low in COMMON or normal in COMMON:
        score = min(score, 10)
        tips.insert(0, "This is a very common password. Replace it completely.")

    score = max(0, min(score, 100))
    label = ("Weak" if score < 40 else "Fair" if score < 60
             else "Good" if score < 80 else "Strong")
    if not tips:
        tips.append("No obvious problems. Use it for one account only.")
    return score, label, tips
