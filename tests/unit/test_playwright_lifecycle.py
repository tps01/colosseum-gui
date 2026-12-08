"""Playwright sync driver must be stopped before another one starts."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

import pytest


class _Page:
    def set_default_timeout(self, timeout: int) -> None:
        _ = timeout


class _Context:
    def new_page(self) -> _Page:
        return _Page()

    def close(self) -> None:
        return


class _Browser:
    def new_context(self, **kwargs: object) -> _Context:
        _ = kwargs
        return _Context()

    def close(self) -> None:
        return


class _Launcher:
    def launch(self, *, headless: bool) -> _Browser:
        _ = headless
        return _Browser()


class _SyncPlaywright:
    """Fail the second start until stop() clears the running loop."""

    running = False
    stops = 0

    def __init__(self) -> None:
        if type(self).running:
            raise RuntimeError(
                "It looks like you are using Playwright Sync API inside the asyncio loop.",
            )
        type(self).running = True
        self.chromium = _Launcher()

    def stop(self) -> None:
        type(self).running = False
        type(self).stops += 1


class _Starter:
    def start(self) -> _SyncPlaywright:
        return _SyncPlaywright()


@pytest.mark.parametrize("page_mode", ["existing", "created", "initialization-failure"])
def test_attached_browser_timeout_and_page_ownership(monkeypatch, page_mode) -> None:
    import playwright.sync_api as sync_api
    from colosseum_gui.backends.web.playwright_driver import PlaywrightWebBackend

    page = Mock()
    context = Mock(pages=[page] if page_mode == "existing" else [])
    context.new_page.return_value = page
    browser = Mock(contexts=[context])
    driver = Mock()
    driver.chromium.connect_over_cdp.return_value = browser
    monkeypatch.setattr(sync_api, "sync_playwright", lambda: SimpleNamespace(start=lambda: driver))

    config = {"cdp_url": "http://127.0.0.1:9222", "timeout_s": 0.2}
    if page_mode == "initialization-failure":
        page.set_default_timeout.side_effect = RuntimeError("timeout setup failed")
        with pytest.raises(RuntimeError, match="timeout setup failed"):
            PlaywrightWebBackend(web_id=1, config=config)
    else:
        backend = PlaywrightWebBackend(web_id=1, config=config)
        backend.close()
        backend.close()

    driver.chromium.connect_over_cdp.assert_called_once_with(config["cdp_url"], timeout=200)
    page.set_default_timeout.assert_called_once_with(200)
    if page_mode == "existing":
        page.close.assert_not_called()
        context.new_page.assert_not_called()
    else:
        page.close.assert_called_once_with()
    context.close.assert_not_called()
    browser.close.assert_not_called()
    driver.stop.assert_called_once_with()


def test_two_playwright_backends_in_one_process(monkeypatch: pytest.MonkeyPatch) -> None:
    import playwright.sync_api as sync_api
    from colosseum_gui.backends.web.playwright_driver import PlaywrightWebBackend

    _SyncPlaywright.running = False
    _SyncPlaywright.stops = 0
    monkeypatch.setattr(sync_api, "sync_playwright", lambda: _Starter())
    config = {
        "timeout_s": 1,
        "headed": False,
        "browser": "chromium",
        "url": "about:blank",
    }

    first = PlaywrightWebBackend(web_id=1, config=config)
    first.close()
    second = PlaywrightWebBackend(web_id=2, config=config)
    second.close()

    assert _SyncPlaywright.stops == 2
    assert _SyncPlaywright.running is False


@pytest.mark.parametrize("stage", ["launch", "context", "page", "navigation"])
def test_failed_initialization_releases_driver(monkeypatch: pytest.MonkeyPatch, stage: str) -> None:
    import playwright.sync_api as sync_api
    from colosseum_gui.backends.web.playwright_driver import PlaywrightWebBackend

    _SyncPlaywright.running = False
    _SyncPlaywright.stops = 0
    monkeypatch.setattr(sync_api, "sync_playwright", lambda: _Starter())
    def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError(stage)
    if stage == "launch":
        monkeypatch.setattr(_Launcher, "launch", fail)
    elif stage == "context":
        monkeypatch.setattr(_Browser, "new_context", fail)
    elif stage == "page":
        monkeypatch.setattr(_Context, "new_page", fail)
    else:
        monkeypatch.setattr(_Page, "goto", fail, raising=False)
    with pytest.raises(RuntimeError, match=stage):
        PlaywrightWebBackend(web_id=1, config={"url": "https://example.test"})
    assert not _SyncPlaywright.running
    assert _SyncPlaywright.stops == 1
