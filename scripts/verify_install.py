"""Print versions of the main packages used in the sample setup."""
from importlib import import_module

MODULES = {
    "OpenCV": "cv2",
    "NumPy": "numpy",
    "Pillow": "PIL",
    "PySide6": "PySide6",
}

for label, module_name in MODULES.items():
    try:
        module = import_module(module_name)
        print(f"{label}: {getattr(module, '__version__', 'import successful')}")
    except ImportError as exc:
        print(f"{label}: NOT INSTALLED ({exc})")
