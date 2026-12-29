# Utility Dashboard

## What it is

A desktop-style utility dashboard written in Python and served with Streamlit.
It combines a typing speed tester, a file integrity tracker, and cryptography
practice puzzles in one app.

The typing tester generates random words at easy, medium, or hard difficulty
and calculates raw WPM, net WPM, and accuracy. The file integrity tracker uses
SHA-256 hashes to show whether selected files have changed. The cryptography
page generates Aristocrat and Patristocrat puzzles using K1, K2, or K3 cipher
keys.

## Requirements

- Python 3.9 or later.
- Windows.
- A working internet connection for the Streamlit environment, if needed.
- The dependencies listed in `requirements.txt`:
  - `streamlit`
  - `JPype1`
  - `wonderwords`
  - `plotly`
- Java is required for the cryptography puzzles. The app includes the required
  JAR files and starts the JVM automatically.

## Run the application

### Run from source

1. Clone the repository, open Command Prompt, and change to the project folder:

   ```cmd
   cd /d C:\path\to\combined-gui
   ```

2. (Optional) Create and activate a virtual environment:

   ```cmd
   py -m venv .venv
   .venv\Scripts\activate.bat
   ```

3. Install the dependencies:

   ```cmd
   py -m pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```cmd
   py -m streamlit run main.py
   ```

   Streamlit will open the app in your default browser. If it does not open
   automatically, use the local address shown in Command Prompt.

### Use a packaged executable

1. Build the executable with PyInstaller:

   ```cmd
   py -m pip install pyinstaller
   py -m PyInstaller UtilityDashboard.spec
   ```

2. Open the generated folder:

   ```cmd
   cd /d dist\UtilityDashboard
   ```

3. Run the packaged app:

   ```cmd
   "UtilityDashboard.exe"
   ```

## How to use it

Use the navigation menu on the left to switch between the dashboard tools.

### Typing Speed Tester

Choose `easy`, `medium`, or `hard`, enter a word count from 1 to 40, and select
`Generate Text`. Start typing in the text box when the test appears. Raw WPM,
net WPM, and accuracy are calculated when the test is finished.

Select `Show Past Runs` to view typing test records. Typing results are saved
locally in SQLite.

### File Integrity Tracker

Select `Select Files` to add files to the tracker. The app records their
SHA-256 hashes and compares them whenever the page is refreshed or reopened.
Use `Update Files` to save new hashes for existing files, `Delete File` to stop
tracking a file, or `Recheck Integrity` to refresh the status.

### Cryptography Puzzles

Choose a key type (`K1`, `K2`, or `K3`) and a format (`Aristocrat` or
`Patristocrat`). Enter one guessed letter in each letter box, then select
`Check Answer` to verify the solution. `Hint` reveals up to three mappings,
`Clear` resets the entered guesses, and `New Problem` generates another puzzle.
The random quote data comes from ZenQuotes.

## Where data is stored

The app stores its SQLite database at:

```text
%LOCALAPPDATA%\UtilityDashboard\GuiDatabase.sqlite
```

This database contains typing speed results and tracked file paths and hashes.

## Motivation

I wanted to put several of my Python projects together in one dashboard instead
of leaving them as separate programs. This project was also a way to practice
working with Streamlit, SQLite, Plotly, JPype, and custom frontend components. Also I wanted to try and combine multiple programming languages in one project.
The typing tester is based on a random word challenge, the file tracker is useful
for checking whether files have been modified, and the cryptography puzzles are
for practicing substitution cipher solving.

## FYI

For K3 puzzles, the mapping may differ between Aristocrat and Patristocrat
puzzles because K3 generates a random offset each time it is used. The generated
mapping can occasionally match, but that is just a random chance.
