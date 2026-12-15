"""Regression test: importing the package the way KiCad does must
register the ActionPlugin.

KiCad's PCM loader imports the plugin package (plugins/__init__.py)
and nothing else. v1.0.0-v1.1.0 shipped a do-nothing __init__, so
cplfix.py was never imported, CplfixPlugin().register() never ran,
and the plugin never appeared in Tools > External Plugins — while
every unit test passed, because they import cplfix.py directly.
Caught by a real KiCad 10.0.5 install on 2026-12-15.

These tests run the import in a subprocess for a clean interpreter:
once with a stubbed pcbnew (a plugin must register), once without
(importing outside KiCad must stay silent and harmless).

Run:  python3 -m unittest discover -s tests -v
"""

import os
import subprocess
import sys
import unittest

PLUGINS_DIR = os.path.join(os.path.dirname(__file__), "..", "plugins")

LOADER = r"""
import importlib.util
import os
import sys
import types

plugins_dir = os.path.abspath(sys.argv[1])
with_pcbnew = sys.argv[2] == "with-pcbnew"

if with_pcbnew:
    registered = []

    class ActionPlugin(object):
        def register(self):
            self.defaults()
            registered.append(self)

    stub = types.ModuleType("pcbnew")
    stub.ActionPlugin = ActionPlugin
    stub.REGISTERED = registered
    sys.modules["pcbnew"] = stub

spec = importlib.util.spec_from_file_location(
    "cplfix_test_pkg",
    os.path.join(plugins_dir, "__init__.py"),
    submodule_search_locations=[plugins_dir],
)
pkg = importlib.util.module_from_spec(spec)
sys.modules["cplfix_test_pkg"] = pkg
spec.loader.exec_module(pkg)

if with_pcbnew:
    names = [getattr(p, "name", "") for p in sys.modules["pcbnew"].REGISTERED]
    print("REGISTERED %d" % len(names))
    for n in names:
        print("NAME %s" % n)
else:
    print("REGISTERED 0")
"""


def _run_loader(with_pcbnew):
    proc = subprocess.run(
        [sys.executable, "-c", LOADER, PLUGINS_DIR,
         "with-pcbnew" if with_pcbnew else "no-pcbnew"],
        capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, (
        "package import failed (rc=%d):\n%s" % (proc.returncode, proc.stderr)
    )
    return proc.stdout


class TestPackageRegistration(unittest.TestCase):
    def test_package_import_registers_plugin(self):
        out = _run_loader(with_pcbnew=True)
        self.assertIn("REGISTERED 1", out)
        self.assertIn("NAME CPLfix", out)

    def test_package_import_without_kicad_is_harmless(self):
        out = _run_loader(with_pcbnew=False)
        self.assertIn("REGISTERED 0", out)


if __name__ == "__main__":
    unittest.main()
