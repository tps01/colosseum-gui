.. _desktop-drivers-and-locators:

Desktop drivers and locators
----------------------------

Use ``sim`` for fixtures. ``flaui`` is the Windows desktop default and exposes
UI Automation selectors and tree operations. ``generic`` handles images,
coordinates, and keys on Windows or Linux X11/XWayland. It does not provide
UIA tree, text, visible, or enabled operations. A Sim procedure that uses those
operations cannot run unchanged on ``generic``.

Desktop drivers need an interactive, unlocked session on the machine that can
access the application. SSH X forwarding does not forward a UIA tree. On
Windows the application and automation need compatible privileges. Start with
the Notepad procedure before testing an elevated or custom-rendered app.

Prefer an automation ID. Use a well-scoped XPath when no stable ID exists::

   col.gui.desktop.click(desktop_id=1, automation_id="SaveButton")
   col.gui.desktop.click(desktop_id=1, xpath="//Button[@AutomationId='SaveButton']")

Check that the active window and locator match. Use ``capture_tree`` with
FlaUI and its supported ``wait`` operations for the next observable state.
Generic desktop needs a verified image strategy or observed side effect.
For custom controls, keep window position, size, focus, theme, and display
scaling consistent. Coordinates refer to the input surface and can differ
from screenshot pixels. See :doc:`/guides/visual_workflows` for baselines
and evidence, and :doc:`/guides/development` for bridge/runtime details.
