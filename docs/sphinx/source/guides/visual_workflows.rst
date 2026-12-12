Visual evidence and timing
==========================

Run the self-contained sim example from this repository root::

   colosseum run examples/visual_checks.py -g examples/configs/config.gui.sim.toml

No browser, display server or product application is used. The committed
``sim_blue.png`` is a fixed 64 x 48 expected image, and ``contrast.png`` has known
black/white regions. These fixtures are independent of the screenshots captured
during the run. Expected: PASS, two timing measurements, a contrast measurement
of 21, screenshot PNG plus ``.png.meta.json``, and tree JSON under ``captures/``.

.. literalinclude:: ../../../../examples/visual_checks.py
   :language: python

On a real product, capture a candidate screenshot, review it, then commit it as
the expected baseline. A test must compare against that reviewed image; copying
the current screenshot over the baseline inside the test defeats the check.
Baseline paths are CWD-relative or absolute. Actual screenshot paths can resolve
under the active run directory. Equal image dimensions are required; a mismatch
is ERROR. Pixel differences above ``threshold`` count toward ``max_diff_ratio``.
A failed comparison attempts to save an ``*_diff.png`` beside the actual image.

Keep viewport/window size, display scaling, theme, font rendering and browser
version consistent. Screenshot coordinates are image pixels; use the metadata
sidecar to check dimensions and DPI before choosing foreground/background boxes.
Sample flat areas inside glyph/background regions: averaging antialiased edges
changes the contrast result. The synthetic contrast example demonstrates the
calculation, not a complete accessibility assessment of a product screen.

``measure_action_latency_ms`` performs the click and measures until that call
returns. It does not wait for a business operation to finish. Follow it with an
explicit ``wait`` for the resulting product state. ``measure_navigation_ms``
reads the backend's last navigation duration. Use distinct evidence keys.

Web and desktop offer the same file-based visual operations, but locator/tree
support depends on the backend. Desktop ``generic`` supports image/coordinates/
keys; UIA tree/visible/text/enabled checks require FlaUI or desktop sim. Preserve
window focus and position for coordinate/image procedures. See :doc:`getting_started`.

Screenshots, trees and sidecars are saved files, without measurement artifact
index rows. Capture requires artifacts enabled. Verification-only can compare
explicit existing image files; live visible/text/enabled verifiers still open a
backend. A previous database alone cannot reconstruct a product UI.

Multi-window product suite (desktop)
------------------------------------

``col.gui.desktop`` drives the application under test from a procedure
launched by the CLI or the operator runner (``colosseum --gui``). The steps
below are for a multi-window product suite, not the sim smoke above.

For a real Windows ``.exe`` (or a small harness) with multiple windows:

1. Keep a **placeholder** ``-g`` TOML in the suite so CLI has a path
   before setup.
2. In suite setup, write a real ``gui.toml`` with absolute ``exe`` /
   ``args`` / ``title``, then
   ``col.config.load_config(..., force=True)`` again (CLI ``-g`` is
   pinned; without ``force=True`` the reload is ignored).
3. Use one ``[gui.desktop]`` row per **windowed** process Colosseum
   should launch and attach to (``driver = "flaui"``, launch ``args=``
   supported; use ``[[gui.desktop]]`` when the file has more than one
   desktop row).
4. Prove async product work with **side-effect files**
   (install Shared; use ``col.shared.verify.snapshot_files`` /
   ``verify_new_file`` / ``verify_no_new_file``), not by re-implementing OCR
   inside Colosseum.
5. **Background / windowless** processes (no UI to attach): start with
   ``subprocess``, keep the ``Popen`` handle, terminate in teardown.
   FlaUI ``close_all()`` only kills apps this plugin launched as desktop
   sessions.
6. Run on an **interactive** desktop session; leave fixture windows
   uncovered (locked / remote sessions without a desktop will flake).

Teaching suite (tiny Tk harness, multi-desktop, hotkey, file wait):

.. code:: bash

   pip install -e ../colosseum-shared
   colosseum run-suite examples/desktop_suite/suite.toml -g examples/desktop_suite/config.toml

See ``examples/desktop_suite/README.md``.

Live automation examples
------------------------

Live webpage on localhost (serves the widget-factory site in
``examples/test_webpage/``, Playwright):

.. code:: bash

   playwright install chromium
   colosseum run examples/test_webpage.py -g examples/test_webpage/config.toml

Live inbox **Notepad** on Windows (FlaUI’s own sample app; UIA3). No
extra install beyond the plugin:

.. code:: bash

   colosseum run examples/test_notepad.py

Live core runner UI as a **child** process (does not drive the window
you launched the test from). Windows attaches by ``process_id`` (FlaUI).
CustomTkinter does not expose native UIA button ids, so this example
screenshots and dumps the tree rather than clicking. Prefer the Notepad
example for a portable desktop smoke. Run from a terminal:

.. code:: bash

   colosseum run examples/test_runner_gui.py

Driver-backed ops (for example ``automation_id=`` on desktop, or tree
waits on web) raise ``GuiCapabilityError`` when the configured driver
cannot perform them. When a capability error occurs, drivers that expose
``capture_tree`` also write ``captures/capability_debug_tree.json``
under the run output directory.

Generic desktop click is best-effort; it can miss if focus or DPI is wrong.
