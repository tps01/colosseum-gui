Getting started
===============

Install the ``colosseum-gui`` wheel into the same virtual environment as
``colosseum-core``. This plugin drives **product** UI (``col.gui.web`` /
``col.gui.desktop``). It is not the operator runner (``colosseum --gui``).
For live locators, see :ref:`web-drivers-and-locators` and
:ref:`desktop-drivers-and-locators`.

1. Config
---------

Sim TOML::

   [gui.web]
   web_id = 1
   driver = "sim"
   url = "http://127.0.0.1:8080"

   [gui.desktop]
   desktop_id = 1
   driver = "sim"
   title = "SimWindow"

Live desktop rows often set ``exe``, ``args``, and a window ``title``. Web rows
set ``url`` and a browser ``driver``. Prefer the matching namespace for locators
(web: ``css`` / ``test_id`` / ``role``; desktop: ``automation_id`` / ``xpath`` /
image).

2. Procedure + verification
---------------------------

Save **gui_smoke.py** beside the config::

   import colosseum as col

   def main() -> None:
       col.gui.web.navigate(web_id=1, url="http://example.test/start")
       col.gui.web.click(web_id=1, role="button", name="Start")
       col.gui.web.verify_visible(web_id=1, key="status", role="status", name="Running")
       col.gui.web.capture_screenshot(web_id=1, path="captures/web_after_start.png")
       col.gui.desktop.click(desktop_id=1, automation_id="StartBtn")
       col.gui.desktop.verify_text(
           desktop_id=1, key="btn", expected="Running", automation_id="StartBtn",
       )
       col.gui.desktop.capture_screenshot(desktop_id=1, path="captures/desktop_after_start.png")

Desktop and file side-effects often pair with ``col.shared.verify.*`` (install
``colosseum-shared``). A fuller multi-app recipe is
``examples/desktop_suite/`` in this repository.

3. Run
------

Wheel / standalone copy of the files above::

   colosseum run gui_smoke.py -g config.toml

From a repository checkout, the committed smoke uses the same shape::

   colosseum run examples/smoke_test.py -g examples/configs/config.gui.sim.toml

CLI ``-g`` pins the chosen configuration over a ``load_config`` inside an
example script. Use ``force=True`` only for an intentional replacement; see the
`core configuration guide <https://tps01.github.io/colosseum-core/guides/configuration.html>`__.

Expected: exit 0, required PASS checks for ``status`` and ``btn``, plus captured
web/desktop screenshots under the run's ``captures/`` directory. Simulated
results validate procedure flow, not the behavior of a real application.

Copy-out GUI stubs: ``gui/`` in
`colosseum-library <https://github.com/tps01/colosseum-library>`__.
Framework docs: `core hub <https://tps01.github.io/colosseum-core/>`__.

See :doc:`visual_workflows` for image and timing evidence.
