# Colosseum GUI

[![CI](https://github.com/tps01/colosseum-gui/actions/workflows/ci.yml/badge.svg?branch=develop&event=pull_request)](https://github.com/tps01/colosseum-gui/actions/workflows/ci.yml?query=branch%3Adevelop)

## Documentation

API reference (GitHub Pages): <https://tps01.github.io/colosseum-gui/>

[Getting started](https://tps01.github.io/colosseum-gui/guides/getting_started.html) ·
[Config reference](https://tps01.github.io/colosseum-gui/config_reference.html) ·
[Visual and desktop workflows](https://tps01.github.io/colosseum-gui/guides/visual_workflows.html) ·
[Framework hub](https://tps01.github.io/colosseum-core/)

First-party Colosseum plugin for **product UI automation** (`col.gui.web` /
`col.gui.desktop`). This is not the core test-runner UI (`colosseum --gui`).

Web and desktop are separate kinds, like `col.equipment.speca` vs
`col.equipment.oscope`. Drivers implement each kind. For a first sim script,
see [Getting started](https://tps01.github.io/colosseum-gui/guides/getting_started.html).

## Install

Download the wheel from [GitHub Releases](https://github.com/tps01/colosseum-gui/releases)
and install it in the same environment as core. Replace `<version>` with the
version number in the downloaded filename. For development, use
`python -m pip install -r requirements.txt`.

```bash
python -m pip install "./colosseum_gui-<version>-py3-none-any.whl"
playwright install chromium
```

This requires `colosseum-core` `>=0.18,<0.19` and registers the `gui` namespace through
the `colosseum.plugins` entry point.

That package install includes Playwright, desktop drivers (FlaUI + bundled
UIA DLLs on Windows; python-xlib on Linux; mss), and Pillow. On bare
Ubuntu, also run `playwright install-deps` when using headed Chromium.

## Kind x driver matrix

| Kind | Driver | Platforms | Notes |
| --- | --- | --- | --- |
| `gui.web` | `sim` | any | CI / unit tests (web locators only) |
| `gui.web` | `playwright` | Linux, Windows | Role/CSS/`test_id`; `select_option`; nav timing |
| `gui.desktop` | `sim` | any | CI stand-in for the **UIA** desktop surface |
| `gui.desktop` | `flaui` | Windows (default) | UIA3: `automation_id` / role / XPath; image/coord |
| `gui.desktop` | `generic` | Linux, Windows | Image / coordinates / keys only — **not** UIA |

Locators are driver-specific: `col.gui.web` does not take `automation_id`;
`col.gui.desktop` does not take `css` / `test_id`. Use the matching namespace.

**Desktop capability:** treat FlaUI (and desktop `sim`) as the UIA contract —
`verify_text` / `verify_visible` / `verify_enabled` / tree `wait` need that path.
`driver=generic` is the image/coords/keys fallback (Linux X11 / XWayland, or when
you are not using UIA). It raises `GuiCapabilityError` for UIA-only calls; do not
write suites against `sim` and expect them to run on `generic` without changes.

`driver=generic` on Linux is the X11 / X11-forwarded path. AT-SPI is not
forwarded over `ssh -X`; use image or coordinates, not UIA-style locators.

For live setup and selecting reliable locators, see the
[web reference](https://tps01.github.io/colosseum-gui/api/web.html) and the
[desktop reference](https://tps01.github.io/colosseum-gui/api/desktop.html).

**Targets that fail:** do not use Calculator (FlaUI documents that `calc.exe` is
the pre-Windows 8 app only) or Task Manager (often elevated; UIA from a normal
Python process cannot see it). Inbox Notepad is the portable target.

## Develop

```bash
pip install -e ../colosseum-core
pip install -r requirements.txt
pytest
ruff check colosseum_gui
mypy
```

On Windows, validate the FlaUI bridge against a real app:

```bash
python scripts/spike_flaui.py
```

See [starter fuzz testing](https://github.com/tps01/colosseum-gui/blob/main/tests/fuzz/README.md)
for seed replay, optional Atheris runs, and manual coverage reports.
