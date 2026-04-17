"""Tests for module_b — unit + integration tests."""

import os


def test_validate_user_valid():
    from src.module_b import validate_user
    assert validate_user("Alice", 30, "alice@example.com") is True


def test_validate_user_bad_name():
    from src.module_b import validate_user
    assert validate_user("", 30, "alice@example.com") is False


def test_validate_user_bad_age():
    from src.module_b import validate_user
    assert validate_user("Alice", -5, "alice@example.com") is False


def test_validate_user_bad_email():
    from src.module_b import validate_user
    assert validate_user("Alice", 30, "notanemail") is False


def test_validate_password_strong():
    from src.module_b import validate_password
    result = validate_password("StrongP4ss")
    assert result["valid"] is True


def test_validate_password_weak():
    from src.module_b import validate_password
    result = validate_password("weak")
    assert result["valid"] is False


def test_sanitize_input_clean():
    from src.module_b import sanitize_input
    assert sanitize_input("hello world") == "hello world"


def test_sanitize_input_xss():
    from src.module_b import sanitize_input
    result = sanitize_input("<script>alert('xss')</script>")
    assert "<script>" not in result


def test_integration_user_workflow():
    """Integration test: validate user then sanitize their input."""
    from src.module_b import validate_user, sanitize_input
    user_valid = validate_user("Bob", 25, "bob@test.com")
    if user_valid:
        cleaned = sanitize_input("Bob's <script>input</script>")
        assert "<script>" not in cleaned
