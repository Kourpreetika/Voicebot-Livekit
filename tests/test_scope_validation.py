from config.settings import get_scenario_config
from src.scope_validator import ScopeValidator


def test_sales_scope_pricing_block():
    cfg = get_scenario_config("sales")
    validator = ScopeValidator(cfg)
    result = validator.user_is_out_of_scope("Can you share pricing and payment terms?")
    assert result.allowed is False


def test_redirect_phrase_exists():
    cfg = get_scenario_config("sales")
    validator = ScopeValidator(cfg)
    assert len(validator.redirect_phrase) > 0
