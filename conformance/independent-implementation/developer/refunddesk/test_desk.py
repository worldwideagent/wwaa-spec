import pytest
from desk import Desk, Refused


@pytest.fixture
def desk():
    d = Desk()
    d.add_order("o1", 2000)
    d.allow("bot")
    return d


def test_posts_once(desk):
    assert desk.refund("r1", "bot", "o1", 1000)["replayed"] is False
    assert desk.refund("r1", "bot", "o1", 1000)["replayed"] is True
    assert desk.postings("o1") == [("r1", 1000)]


@pytest.mark.parametrize("ceiling, reason", [(800, "OVER_CEILING"), (None, "POLICY_UNKNOWN")])
def test_policy(desk, ceiling, reason):
    desk.set_ceiling(ceiling)
    with pytest.raises(Refused, match=reason):
        desk.refund("r1", "bot", "o1", 1000)
    assert desk.postings("o1") == []
