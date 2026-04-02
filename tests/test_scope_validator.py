from config.settings import get_scenario_config
from src.scope_validator import ScopeValidator


def test_presale_discount_triggers_escalation():
    cfg = get_scenario_config("presale")
    v = ScopeValidator(cfg)
    res = v.user_hits_escalation_topic("Can I get a 50% discount?")
    assert res.allowed is False
    assert "discount" in (res.reason or "").lower()


def test_assistant_leak_detection():
    cfg = get_scenario_config("presale")
    v = ScopeValidator(cfg)
    res = v.assistant_leaks_scope("I can offer 50% discount today.")
    assert res.allowed is False


def test_redirect_phrase_non_empty():
    cfg = get_scenario_config("presale")
    v = ScopeValidator(cfg)
    assert isinstance(v.redirect_phrase, str) and len(v.redirect_phrase) > 10

