#used ai for this (its for the executbale)

import sys
import os
from pathlib import Path
from streamlit.web import cli as stcli

if __name__ == "__main__":
    base = Path(
        getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    )
    os.chdir(base)

    sys.argv = [
        "streamlit",
        "run",
        str(base / "main.py"),
        "--global.developmentMode=false"
    ]

    stcli.main()