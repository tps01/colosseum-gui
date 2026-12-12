"""Desktop GUI APIs (``col.gui.desktop``)."""

from __future__ import annotations

import time

from colosseum.decorators import VerificationResult, command, measurement, verification
from colosseum.logging import get_logger

from colosseum_gui.api import _visual
from colosseum_gui.connections import get_config, get_desktop
from colosseum_gui.locators import describe_target

_logger = get_logger("colosseum.gui")

__all__ = [
    "connect",
    "click",
    "type_text",
    "press_key",
    "hover",
    "wait",
    "wait_stable",
    "capture_screenshot",
    "capture_tree",
    "measure_action_latency_ms",
    "measure_contrast_ratio",
    "verify_text",
    "verify_visible",
    "verify_enabled",
    "verify_visual",
    "verify_contrast",
]


@command
def connect(*, desktop_id: int) -> None:
    """Open (or reuse) a configured desktop surface.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int

    :returns: None

    :raises GuiConnectionError: Desktop backend could not be opened.
    :raises OSError: ``driver=flaui`` on a non-Windows host.
    :raises GuiCapabilityError: Operation not supported by the configured driver.
    """
    cfg = get_config("desktop", desktop_id)
    app = cfg.get("title") or cfg.get("exe") or desktop_id
    _logger.info("Launching desktop app %s", app)
    get_desktop(desktop_id)


@command
def click(
    *,
    desktop_id: int,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    image: str | None = None,
    x: float | None = None,
    y: float | None = None,
    input: str | None = None,
    xpath: str | None = None,
) -> None:
    """Click a control (generic: image/coords; flaui: UIA / XPath).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param role: UIA control role/type (``driver=flaui`` / sim).
    :type role: str | None
    :param name: Accessible name (``driver=flaui`` / sim).
    :type name: str | None
    :param automation_id: UIA AutomationId (``driver=flaui`` / sim).
    :type automation_id: str | None
    :param image: Template PNG path for image click (``generic`` / ``flaui`` / sim).
    :type image: str | None
    :param x: Screen or window X for coordinate click.
    :type x: float | None
    :param y: Screen or window Y for coordinate click.
    :type y: float | None
    :param input: ``invoke`` (UIA default) or ``mouse``.
    :type input: str | None
    :param xpath: UIA XPath locator (``driver=flaui`` / sim).
    :type xpath: str | None

    :returns: None

    :raises GuiCapabilityError: Locator requires a different driver.
    """
    _logger.info(
        "Clicking %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            image=image,
            xpath=xpath,
            x=x,
            y=y,
        ),
        desktop_id,
    )
    get_desktop(desktop_id).click(
        role=role,
        name=name,
        automation_id=automation_id,
        image=image,
        x=x,
        y=y,
        input=input,
        xpath=xpath,
    )


@command
def type_text(
    *,
    desktop_id: int,
    text: str,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    image: str | None = None,
    x: float | None = None,
    y: float | None = None,
    input: str | None = None,
    xpath: str | None = None,
) -> None:
    """Type text into a desktop control or at a click target.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param text: Text to enter.
    :type text: str

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param image: Template image path for desktop matching; None omits image selection. Keep
        scaling and appearance consistent.
    :param x: Horizontal input coordinate for the selected backend; None omits coordinate
        selection.
    :param y: Vertical input coordinate for the selected backend; None omits coordinate
        selection.
    :param input: Input strategy supported by the driver; desktop click uses invoke or mouse.
        None uses the driver default.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: None

    :raises GuiCapabilityError: Operation not supported by the configured driver.
    """
    _logger.info(
        "Typing into %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            image=image,
            xpath=xpath,
            x=x,
            y=y,
        ),
        desktop_id,
    )
    get_desktop(desktop_id).type_text(
        text=text,
        role=role,
        name=name,
        automation_id=automation_id,
        image=image,
        x=x,
        y=y,
        input=input,
        xpath=xpath,
    )


@command
def press_key(*, desktop_id: int, key: str) -> None:
    """Press and release a key or chord (best-effort OS input).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param key: Single key or chord for the desktop backend (for example ``tab``, ``enter``,
        ``escape``, ``backspace``, or ``ctrl+shift+p``). Names are backend-specific.
    :type key: str

    :returns: None
    """
    _logger.info("Pressing %s on desktop %s", key, desktop_id)
    get_desktop(desktop_id).press_key(key=key)


@command
def hover(
    *,
    desktop_id: int,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    image: str | None = None,
    x: float | None = None,
    y: float | None = None,
    xpath: str | None = None,
) -> None:
    """Move the pointer over a control or coordinate.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param image: Template image path for desktop matching; None omits image selection. Keep
        scaling and appearance consistent.
    :param x: Horizontal input coordinate for the selected backend; None omits coordinate
        selection.
    :param y: Vertical input coordinate for the selected backend; None omits coordinate
        selection.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: None

    :raises GuiCapabilityError: Operation not supported by the configured driver.
    """
    _logger.info(
        "Hovering over %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            image=image,
            xpath=xpath,
            x=x,
            y=y,
        ),
        desktop_id,
    )
    get_desktop(desktop_id).hover(
        role=role,
        name=name,
        automation_id=automation_id,
        image=image,
        x=x,
        y=y,
        xpath=xpath,
    )


@command
def wait(
    *,
    desktop_id: int,
    until: str,
    timeout_s: float = 10.0,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    text: str | None = None,
    xpath: str | None = None,
) -> None:
    """Wait until a UIA condition holds (``driver=flaui`` / sim).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param until: ``visible``, ``enabled``, or ``text``.
    :type until: str
    :param timeout_s: Timeout in seconds.
    :type timeout_s: float

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param text: Text used by this operation; exact matching behavior follows the selected
        backend.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: None

    :raises GuiCapabilityError: Tree waits are unsupported on ``driver=generic``.
    """
    condition = until if text is None else f"{until} {text}"
    _logger.info(
        "Waiting for %s to be %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            xpath=xpath,
        ),
        condition,
        desktop_id,
    )
    get_desktop(desktop_id).wait(
        until=until,
        timeout_s=timeout_s,
        role=role,
        name=name,
        automation_id=automation_id,
        text=text,
        xpath=xpath,
    )


@command
def wait_stable(*, desktop_id: int, timeout_s: float = 2.0) -> None:
    """Wait until the window screenshot/geometry settles (best-effort).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param timeout_s: Maximum settle time.
    :type timeout_s: float

    :returns: None
    """
    _logger.info("Waiting for desktop %s to settle", desktop_id)
    get_desktop(desktop_id).wait_stable(timeout_s=timeout_s)


@command
def capture_screenshot(*, desktop_id: int, path: str) -> None:
    """Save a window/desktop screenshot under the active run output directory.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int

    Requires artifacts enabled. Screenshot/tree files and screenshot
    metadata sidecars are saved without measurement artifact-index rows.

    :param path: Path relative to the run output directory.
    :type path: str

    :returns: None
    """
    _logger.info("Capturing screenshot of desktop %s to %s", desktop_id, path)
    _visual.save_screenshot_artifact(
        get_desktop(desktop_id),
        path=path,
        kind="gui_desktop_screenshot",
    )


@command
def capture_tree(*, desktop_id: int, path: str = "captures/desktop_tree.json") -> None:
    """Dump window list (generic) or UIA tree (flaui) as JSON.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int

    Requires artifacts enabled. Screenshot/tree files and screenshot
    metadata sidecars are saved without measurement artifact-index rows.

    :param path: Path relative to the run output directory.
    :type path: str

    :returns: None
    """
    _logger.info("Capturing window tree of desktop %s to %s", desktop_id, path)
    _visual.save_tree_artifact(get_desktop(desktop_id), path=path, kind="gui_desktop_tree")


@measurement
def measure_action_latency_ms(
    *,
    desktop_id: int,
    key: str,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    image: str | None = None,
    x: float | None = None,
    y: float | None = None,
) -> float:
    """Click a target and measure wall time until the call returns.

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param key: Unique measurement key within domain ``gui``.
    :type key: str

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param image: Template image path for desktop matching; None omits image selection. Keep
        scaling and appearance consistent.
    :param x: Horizontal input coordinate for the selected backend; None omits coordinate
        selection.
    :param y: Vertical input coordinate for the selected backend; None omits coordinate
        selection.

    :returns: Action latency in milliseconds.
    :rtype: float
    """
    _ = key
    _logger.info(
        "Measuring click latency on %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            image=image,
            x=x,
            y=y,
        ),
        desktop_id,
    )
    backend = get_desktop(desktop_id)
    started = time.perf_counter()
    backend.click(
        role=role,
        name=name,
        automation_id=automation_id,
        image=image,
        x=x,
        y=y,
    )
    return (time.perf_counter() - started) * 1000.0


@measurement
def measure_contrast_ratio(
    *,
    desktop_id: int,
    key: str,
    path: str,
    fg_x: int,
    fg_y: int,
    fg_w: int,
    fg_h: int,
    bg_x: int,
    bg_y: int,
    bg_w: int,
    bg_h: int,
) -> float:
    """Sample two rectangles from a prior screenshot and measure WCAG contrast.

    :param desktop_id: Unused for sampling; kept for kind symmetry.
    :type desktop_id: int
    :param key: Unique measurement key within domain ``gui``.
    :type key: str
    :param path: Screenshot path relative to the run output directory.
    :type path: str

    :param fg_x: Foreground sample rectangle left edge in screenshot pixels. The rectangle must
        fit inside the image; width and height must be positive.
    :param fg_y: Foreground sample rectangle top edge in screenshot pixels. The rectangle must
        fit inside the image; width and height must be positive.
    :param fg_w: Foreground sample rectangle width in screenshot pixels. The rectangle must fit
        inside the image; width and height must be positive.
    :param fg_h: Foreground sample rectangle height in screenshot pixels. The rectangle must fit
        inside the image; width and height must be positive.
    :param bg_x: Background sample rectangle left edge in screenshot pixels. The rectangle must
        fit inside the image; width and height must be positive.
    :param bg_y: Background sample rectangle top edge in screenshot pixels. The rectangle must
        fit inside the image; width and height must be positive.
    :param bg_w: Background sample rectangle width in screenshot pixels. The rectangle must fit
        inside the image; width and height must be positive.
    :param bg_h: Background sample rectangle height in screenshot pixels. The rectangle must fit
        inside the image; width and height must be positive.

    :returns: Contrast ratio.
    :rtype: float
    """
    _ = (desktop_id, key)
    _logger.info("Measuring contrast in %s", path)
    return _visual.measure_contrast_ratio_from_path(
        path=path,
        fg_x=fg_x,
        fg_y=fg_y,
        fg_w=fg_w,
        fg_h=fg_h,
        bg_x=bg_x,
        bg_y=bg_y,
        bg_w=bg_w,
        bg_h=bg_h,
    )


@verification
def verify_text(
    *,
    desktop_id: int,
    key: str,
    expected: str,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    xpath: str | None = None,
    optional: bool = False,
) -> VerificationResult:
    """Verify control text equals ``expected`` (``flaui`` / sim).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param key: Verification key.
    :type key: str
    :param expected: Expected text.
    :type expected: str
    :param optional: When ``True``, FAIL/ERROR is retained but excluded from the aggregate verdict.
    :type optional: bool

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: Pass/fail result.
    :rtype: VerificationResult

    :raises GuiCapabilityError: Unsupported on ``driver=generic``.
    """
    _ = key
    _logger.info(
        "Verifying text of %s on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            xpath=xpath,
        ),
        desktop_id,
    )
    return _visual.verify_text_equals(
        get_desktop(desktop_id),
        expected=expected,
        optional=optional,
        role=role,
        name=name,
        automation_id=automation_id,
        xpath=xpath,
    )


@verification
def verify_visible(
    *,
    desktop_id: int,
    key: str,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    xpath: str | None = None,
    optional: bool = False,
) -> VerificationResult:
    """Verify a control is visible (``flaui`` / sim).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param key: Verification key.
    :type key: str
    :param optional: When ``True``, FAIL/ERROR is retained but excluded from the aggregate verdict.
    :type optional: bool

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: Pass/fail result.
    :rtype: VerificationResult

    :raises GuiCapabilityError: Unsupported on ``driver=generic``.
    """
    _ = key
    _logger.info(
        "Verifying %s is visible on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            xpath=xpath,
        ),
        desktop_id,
    )
    return _visual.verify_is_visible(
        get_desktop(desktop_id),
        optional=optional,
        fail_message="control is not visible",
        role=role,
        name=name,
        automation_id=automation_id,
        xpath=xpath,
    )


@verification
def verify_enabled(
    *,
    desktop_id: int,
    key: str,
    role: str | None = None,
    name: str | None = None,
    automation_id: str | None = None,
    xpath: str | None = None,
    optional: bool = False,
) -> VerificationResult:
    """Verify a control is enabled (``flaui`` / sim).

    :param desktop_id: Configured ``gui.desktop`` id from bench TOML.
    :type desktop_id: int
    :param key: Verification key.
    :type key: str
    :param optional: When ``True``, FAIL/ERROR is retained but excluded from the aggregate verdict.
    :type optional: bool

    :param role: Accessible role/control type; requires a tree-capable driver. None omits this
        selector.
    :param name: Accessible element name; None omits this selector. Prefer a stable, unique
        name.
    :param automation_id: UIA AutomationId for FlaUI or desktop sim; None omits this selector.
    :param xpath: XPath locator supported by the selected driver (web DOM or desktop UIA); None
        omits it.

    :returns: Pass/fail result.
    :rtype: VerificationResult

    :raises GuiCapabilityError: Unsupported on ``driver=generic``.
    """
    _ = key
    _logger.info(
        "Verifying %s is enabled on desktop %s",
        describe_target(
            role=role,
            name=name,
            automation_id=automation_id,
            xpath=xpath,
        ),
        desktop_id,
    )
    return _visual.verify_is_enabled(
        get_desktop(desktop_id),
        optional=optional,
        fail_message="control is not enabled",
        role=role,
        name=name,
        automation_id=automation_id,
        xpath=xpath,
    )


@verification
def verify_visual(
    *,
    key: str,
    path: str,
    baseline: str,
    max_diff_ratio: float = 0.01,
    threshold: int = 16,
    optional: bool = False,
) -> VerificationResult:
    """Compare a desktop screenshot to a baseline PNG.

    :param key: Verification key.
    :type key: str
    :param path: Actual screenshot path.
    :type path: str
    :param baseline: Baseline PNG path.
    :type baseline: str
    :param max_diff_ratio: Maximum allowed differing-pixel fraction.
    :type max_diff_ratio: float
    :param threshold: Per-channel difference threshold.
    :type threshold: int
    :param optional: When ``True``, FAIL/ERROR is retained but excluded from the aggregate verdict.
    :type optional: bool

    :returns: Pass/fail result.
    :rtype: VerificationResult
    """
    _ = key
    _logger.info("Comparing screenshot %s to %s", path, baseline)
    return _visual.verify_visual_paths(
        path=path,
        baseline=baseline,
        max_diff_ratio=max_diff_ratio,
        threshold=threshold,
        optional=optional,
    )


@verification
def verify_contrast(
    *,
    key: str,
    minimum: float = 4.5,
    optional: bool = False,
) -> VerificationResult:
    """Verify a prior ``measure_contrast_ratio`` meets ``minimum``.

    :param key: Measurement key shared with ``measure_contrast_ratio``.
    :type key: str
    :param minimum: Minimum contrast ratio.
    :type minimum: float
    :param optional: When ``True``, FAIL/ERROR is retained but excluded from the aggregate verdict.
    :type optional: bool

    :returns: Pass/fail result.
    :rtype: VerificationResult
    """
    _logger.info("Verifying contrast for %s", key)
    return _visual.verify_contrast_key(
        key=key,
        command_candidates=("desktop.measure_contrast_ratio",),
        minimum=minimum,
        optional=optional,
    )
