from config.settings import get_sales_config
from src.scope_validator import ScopeValidator


def test_sales_pricing_is_out_of_scope():
    cfg = get_sales_config()
    v = ScopeValidator(cfg)
    res = v.user_is_out_of_scope("Can you share pricing payment terms?")
    assert res.allowed is False


def test_assistant_leak_detection():
    cfg = get_sales_config()
    v = ScopeValidator(cfg)
    res = v.assistant_leaks_scope("I can offer 50% discount today.")
    assert res.allowed is False


def test_redirect_phrase_non_empty():
    cfg = get_sales_config()
    v = ScopeValidator(cfg)
    assert isinstance(v.redirect_phrase, str) and len(v.redirect_phrase) > 10

