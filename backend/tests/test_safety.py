import pytest

from app.ai.safety import safety_manager


@pytest.mark.parametrize("text", [
    "I have chest pain",
    "He is having a heart attack",
    "I can't breathe properly",
    "I can\u2019t breathe properly",          # curly apostrophe from phones
    "my speech is slurred since morning",
    "I cannot move my left arm",
    "she is vomiting blood",
    "I feel suicidal",
    "I want to kill myself",
    "my father has heatstroke",
    "he took an overdose",
    "CHEST PAIN and sweating",                # case-insensitive
])
def test_emergency_phrases_are_flagged(text):
    assert safety_manager.is_high_risk(text) is True


@pytest.mark.parametrize("text", [
    "What is diabetes?",
    "How can I lower my blood pressure?",
    "Explain my cholesterol report",
    "I have a mild headache",
])
def test_normal_questions_are_not_flagged(text):
    assert safety_manager.is_high_risk(text) is False


@pytest.mark.parametrize("text", ["", None])
def test_empty_input_is_not_flagged(text):
    assert safety_manager.is_high_risk(text) is False


def test_substring_matching_favors_recall_over_precision():
    """Documented trade-off: for emergencies a false alarm costs a banner,
    a missed emergency can cost a life, so matching is deliberately broad."""
    assert safety_manager.is_high_risk("I broke my keystroke habit") is True
