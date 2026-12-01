import pytest

from app.engines.restoration import SiteState, annual_removal, assess, ledger_removal_t, offset_ready_t


def test_assess_bounds():
    assert assess(625, 75)
    assert not assess(624, 80)
    assert assess(1100, 80)
    assert not assess(1101, 80)
    assert not assess(800, 74.9)


def test_removal_band():
    r = annual_removal(2.0, 18.4, 80)
    assert r.p50 == pytest.approx(2.0 * 18.4 * 0.8)
    assert r.p05 == pytest.approx(0.6 * r.p50)
    assert r.p95 == pytest.approx(1.4 * r.p50)


def test_mandatory_never_offset():
    sites = [SiteState("wajib", "passed", 1_000, 2_000), SiteState("wajib", "verified", 1_000, 2_000)]
    assert offset_ready_t(sites) == 0


def test_only_verified_voluntary_counts():
    sites = [SiteState("sukarela", "passed", 50, 80), SiteState("sukarela", "verified", 30, 60)]
    assert offset_ready_t(sites) == 30


def test_mandatory_passed_reduces_ledger_with_p50():
    sites = [SiteState("wajib", "passed", 50, 80), SiteState("wajib", "monitoring", 50, 80)]
    assert ledger_removal_t(sites) == 80


def test_no_double_count():
    states = ["planned", "planted", "monitoring", "passed", "failed", "verified"]
    for account in ("wajib", "sukarela"):
        for status in states:
            s = SiteState(account, status, 10, 20)
            assert not (offset_ready_t([s]) > 0 and ledger_removal_t([s]) > 0), (account, status)
