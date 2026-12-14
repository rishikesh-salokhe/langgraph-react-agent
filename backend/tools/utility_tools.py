import re
import uuid
import random
from langchain.tools import tool


@tool
def random_generator(type: str, min_val: int = 1, max_val: int = 100, count: int = 1) -> str:
    """Generate random values.
    type options:
    - 'number' → random integer between min_val and max_val
    - 'float'  → random decimal between min_val and max_val
    - 'uuid'   → unique UUID(s)
    Example: type='number', min_val=1, max_val=100, count=5
    """
    if type == "number":
        nums = [random.randint(min_val, max_val) for _ in range(count)]
        return str(nums[0]) if count == 1 else f"Random numbers: {nums}"
    elif type == "float":
        nums = [round(random.uniform(min_val, max_val), 4) for _ in range(count)]
        return str(nums[0]) if count == 1 else f"Random floats: {nums}"
    elif type == "uuid":
        ids = [str(uuid.uuid4()) for _ in range(count)]
        return "\n".join(ids)
    return "Unknown type. Use: number, float, uuid"


@tool
def password_checker(password: str) -> str:
    """Check the strength of a password and suggest improvements."""
    score = 0
    feedback = []

    if len(password) >= 8:
        score += 1
    else:
        feedback.append("❌ At least 8 characters required")

    if len(password) >= 12:
        score += 1
    else:
        feedback.append("💡 12+ characters strongly recommended")

    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("❌ Add uppercase letters (A-Z)")

    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append("❌ Add lowercase letters (a-z)")

    if re.search(r"\d", password):
        score += 1
    else:
        feedback.append("❌ Add numbers (0-9)")

    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 1
    else:
        feedback.append("❌ Add special characters (!@#$%^&*)")

    levels = {
        0: "Very Weak 🔴", 1: "Very Weak 🔴", 2: "Weak 🟠",
        3: "Fair 🟡", 4: "Good 🟢", 5: "Strong 💪", 6: "Very Strong 🔒"
    }
    strength = levels.get(score, "Very Strong 🔒")
    result = f"Strength: {strength} ({score}/6)\n"
    result += "\n".join(feedback) if feedback else "✅ Excellent password!"
    return result


@tool
def word_counter(text: str) -> str:
    """Count words, characters, sentences, paragraphs, and reading time.
    Paste any text to get detailed statistics.
    """
    words = text.split()
    unique_words = len(set(w.lower().strip(".,!?;:\"'") for w in words))
    chars_total = len(text)
    chars_no_spaces = len(text.replace(" ", ""))
    sentences = len([s for s in re.split(r"[.!?]+", text.strip()) if s.strip()])
    paragraphs = len([p for p in text.split("\n\n") if p.strip()])
    reading_time = max(1, len(words) // 200)

    return (
        f"Words: {len(words)}\n"
        f"Unique words: {unique_words}\n"
        f"Characters (with spaces): {chars_total}\n"
        f"Characters (no spaces): {chars_no_spaces}\n"
        f"Sentences: {sentences}\n"
        f"Paragraphs: {paragraphs}\n"
        f"Reading time: ~{reading_time} min"
    )