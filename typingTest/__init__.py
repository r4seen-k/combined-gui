#lowk had ai help with this

import streamlit.components.v1 as components
from pathlib import Path
import sys

if getattr(sys, "frozen", False):
    component_path = Path(sys._MEIPASS) / "typingTest" / "frontend"
else:
    component_path = Path(__file__).parent / "frontend"

_component = components.declare_component(
    "typingTest",
    path=str(component_path)
)

def typingTest(referenceText, key=None):
    return _component(
        referenceText=referenceText,
        key=key,
        default={"text": "", "elapsedMs": 0, "finished": False}
    )