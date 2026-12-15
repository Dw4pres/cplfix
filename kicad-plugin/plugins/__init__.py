# CPLfix KiCad plugin package.
#
# KiCad's PCM loader imports this package and nothing else, so the
# ActionPlugin in cplfix.py registers only if this file imports it.
# (v1.0.0-v1.1.0 shipped a do-nothing __init__ and the plugin never
# appeared in Tools > External Plugins; caught by a real KiCad 10
# install on 2026-12-15.)

import os
import sys

# Make the package directory itself importable so the plain-module
# fallback below (and cplfix.py's own "import cplfix_core") works no
# matter how KiCad loaded this package.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from . import cplfix  # noqa: F401
except ImportError:
    import cplfix  # noqa: F401
