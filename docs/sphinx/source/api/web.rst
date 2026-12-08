.. _web-drivers-and-locators:

Browser driver and locators
---------------------------

Use ``sim`` for fixtures or ``playwright`` for a real browser on Windows or
Linux. Run ``playwright install chromium`` after installing the plugin. On
bare Ubuntu, install browser system dependencies with ``playwright install-deps``.
See :doc:`/guides/getting_started` and :doc:`/config_reference` for launch and
configuration.

Prefer an accessible role/name or a product-owned test ID. CSS is useful for
stable attributes. Avoid generated classes and positional XPath. Check locator
uniqueness against the live page::

   col.gui.web.click(web_id=1, role="button", name="Save")
   col.gui.web.click(web_id=1, test_id="save-button")
   col.gui.web.click(web_id=1, css="button[data-action='save']")

These are alternate selectors. Use a tree-based ``wait`` for visible state
after a click or verify the operation's side effect. To diagnose a failure,
check the current page and capture the screenshot and tree. Capability errors
can write ``captures/capability_debug_tree.json``.
