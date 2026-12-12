from lab.canary import StickyRouter


def test_assignment_stays_sticky_when_canary_percentage_increases(monkeypatch):
    router = StickyRouter()
    monkeypatch.setattr(router, "bucket", lambda session_id: 10)

    router.set_percent(5)
    assert router.assign("already-open") == "stable"

    router.set_percent(25)
    assert router.assign("already-open") == "stable"
    assert router.assign("new-session") == "canary"


def test_abort_drains_existing_canaries_and_assigns_new_sessions_stable(monkeypatch):
    router = StickyRouter()
    monkeypatch.setattr(
        router,
        "bucket",
        lambda session_id: {"canary-z": 1, "canary-a": 2, "stable": 90}.get(session_id, 0),
    )
    router.set_percent(25)
    assert router.assign("canary-z") == "canary"
    assert router.assign("canary-a") == "canary"
    assert router.assign("stable") == "stable"

    assert router.abort() == ["canary-a", "canary-z"]
    assert router.canary_percent == 0
    assert router.assign("canary-z") == "canary"
    assert router.assign("after-abort") == "stable"


def test_end_session_releases_assignment_for_a_future_session(monkeypatch):
    router = StickyRouter()
    monkeypatch.setattr(router, "bucket", lambda session_id: 10)
    router.set_percent(5)
    assert router.assign("ticket") == "stable"

    router.end_session("ticket")
    router.set_percent(25)
    assert router.assign("ticket") == "canary"
