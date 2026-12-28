#lowk had ai help with this

import streamlit.components.v1 as components
from pathlib import Path

_component = components.declare_component(
    "typingTest",
    path=str(Path(__file__).parent / "frontend")
)

def typingTest(referenceText, key=None):
    return _component(
        referenceText = referenceText,
        key = key,
        default={"text": "", "elapsedMs": 0, "finished": False}
    )