"""Sample source module B — data validation with moderate complexity."""

def validate_user(name: str, age: int, email: str) -> bool:
    """Validate user data."""
    if not name or len(name) < 2:
        return False
    if age < 0 or age > 150:
        return False
    if "@" not in email:
        return False
    if "." not in email.split("@")[-1]:
        return False
    return True


def validate_password(password: str) -> dict:
    """Validate password strength."""
    result = {"valid": True, "errors": []}
    if len(password) < 8:
        result["valid"] = False
        result["errors"].append("Too short")
    if not any(c.isupper() for c in password):
        result["valid"] = False
        result["errors"].append("No uppercase")
    if not any(c.islower() for c in password):
        result["valid"] = False
        result["errors"].append("No lowercase")
    if not any(c.isdigit() for c in password):
        result["valid"] = False
        result["errors"].append("No digit")
    return result


def sanitize_input(value: str) -> str:
    """Sanitize user input."""
    dangerous = ["<script>", "javascript:", "onerror=", "onload="]
    cleaned = value
    for d in dangerous:
        if d.lower() in cleaned.lower():
            cleaned = cleaned.replace(d, "")
    return cleaned.strip()
