import pytest
from core.currency_converter import CurrencyConverter

@pytest.fixture
def converter():
    rates = {
        "exalted": 200.0,
        "divine": 0.5,

    }
    return CurrencyConverter(rates, "chaos")

def test_chaos_to_exalted(converter):
    result = converter.convert(2, "chaos", "exalted")
    assert result == 400

def test_exalted_to_chaos(converter):
    result = converter.convert(400, "exalted", "chaos")
    assert result == 2

def test_divine_to_exalted(converter):
    result = converter.convert(1, "divine", "exalted")
    assert result == 400

def test_same_currency(converter):
    result = converter.convert(10, "divine", "divine")
    assert result == 10

def test_invalid_currency(converter):
    with pytest.raises(ValueError):
        converter.convert(10, "invalid", "chaos")

def test_negative_amount(converter):
    with pytest.raises(ValueError):
        converter.convert(-10, "chaos", "divine")

def test_zero_amount(converter):
    assert converter.convert(0, "chaos", "divine") == 0

def test_convert_all(converter):
    results = converter.convert_all(2, "chaos")

    assert results == {
        "chaos": 2,
        "exalted": 400,
        "divine": 1,
    }
