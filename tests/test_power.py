from ymd.power import SleepInhibitor


def test_non_windows_sleep_inhibitor_is_noop():
    inhibitor = SleepInhibitor(system="Linux")

    with inhibitor.prevent_sleep():
        assert inhibitor.status()["active"] is True
        assert inhibitor.status()["supported"] is False

    assert inhibitor.status()["active"] is False


def test_windows_sleep_inhibitor_ref_counts_state_changes(monkeypatch):
    calls = []
    inhibitor = SleepInhibitor(system="Windows")
    monkeypatch.setattr(inhibitor, "_set_windows_state", lambda flags: calls.append(flags) or True)

    inhibitor.acquire()
    inhibitor.acquire()
    inhibitor.release()
    inhibitor.release()

    assert calls == [0x80000000 | 0x00000001 | 0x00000040, 0x80000000]
    assert inhibitor.active_count == 0


def test_sleep_inhibitor_releases_after_exception(monkeypatch):
    calls = []
    inhibitor = SleepInhibitor(system="Windows")
    monkeypatch.setattr(inhibitor, "_set_windows_state", lambda flags: calls.append(flags) or True)

    try:
        with inhibitor.prevent_sleep():
            raise RuntimeError("boom")
    except RuntimeError:
        pass

    assert calls[-1] == 0x80000000
    assert inhibitor.active_count == 0
