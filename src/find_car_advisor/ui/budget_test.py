import pytest

from find_car_advisor.entities import BuyerPreferences
from find_car_advisor.ui.budget import gave_only_budget, has_budget


@pytest.mark.parametrize(
    ("preferences", "expected"),
    [
        (BuyerPreferences(text="עד 80 אלף, משהו למשפחה"), True),
        (BuyerPreferences(budget=80000), True),
        (BuyerPreferences(text="רכב משפחתי", budget=80000), True),
        (BuyerPreferences(), False),
        (BuyerPreferences(text="רכב משפחתי וחסכוני", features=["משפחתי"]), False),
    ],
)
def test_has_budget(preferences, expected):
    assert has_budget(preferences) is expected


@pytest.mark.parametrize(
    ("preferences", "expected"),
    [
        (BuyerPreferences(budget=80000), True),
        (BuyerPreferences(text="עד 80 אלף ש\"ח"), True),
        (BuyerPreferences(text="תקציב 60000"), True),
        (BuyerPreferences(text="עד 80 אלף, משהו למשפחה"), False),
        (BuyerPreferences(budget=80000, features=["משפחתי"]), False),
        (BuyerPreferences(text="רכב משפחתי"), False),
    ],
)
def test_gave_only_budget(preferences, expected):
    assert gave_only_budget(preferences) is expected
