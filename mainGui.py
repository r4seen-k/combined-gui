from database import Database

from wonderwords import RandomWord
from tkinter import filedialog
from itertools import cycle


import random
import time
import os
import hashlib
import jpype
import tkinter as tk
import streamlit as st
import plotly.express as px


class MainGui:
    def __init__(self) -> None:     
        self.speedTestDatabase = Database(
            "speedCheckTable",
            [("Words", "int"), ("RawWPM", "int"), ("NetWPM", "int"), ("Accuracy", "int"), ("Mode", "str"),]
            )
        
        self.fileIntegrityTable = Database("fileIntegrityTable", [("FilePath", "str"), ("HashValue", "str")])
        

        st.set_page_config(page_title="Utility Dashboard", layout="wide")

        page = st.sidebar.selectbox(
            "Navigation",
            ["Dashboard", "Typing Speed Tester", "File Integrity Tracker", "Cryptography Puzzles"],
        )

        if (page == "Dashboard"):
            with st.container(border=True):
                st.title("Utility Dashboard")
                st.write("Choose a tool to get started.")
                
            st.write("")
            st.write("")        # for some empty space
            st.write("")
        
            columns = st.columns(3)
            for column, name, description in zip(
                columns,
                ["Typing Speed Tester", "File Integrity Tracker", "Cryptography Puzzles"],
                ["Test your typing speed across various difficulties and view your results (wpm)", "Make sure your files havent been tampered with", "Solve aristocrats and patristocrats to test your cryptography skills"]
            ):
                with column:
                    st.subheader(name)
                    st.divider()
                    st.caption(description)
                    
            with columns[0]:
                st.write("")
                st.write("")
                
                st.write("**Example Text:**")
                st.write("placebo help no there obedient master samurai paradoxical epitome nowhere fjord esoteric true caliginous")
                st.text_input("")
                
            with columns[1]:
                changed = []
                unChanged = []
                try:
                    self.fileIntegrityTable.connect()
                    for id, filePath, hashVal in self.fileIntegrityTable.readAll():
                        if (hashVal == self.hashFile(filePath)):
                            unChanged.append(self.getFileName(filePath))
                        else:
                            changed.append(self.getFileName(filePath))
                
                finally:
                    self.fileIntegrityTable.disconnect()
                    
                if (changed or unChanged):
                    figure = px.pie(
                        names=["Modified", "Unchanged"], 
                        values=[len(changed), len(unChanged)],
                        title="Integrity of Tracked Files",
                        color=["Modified", "Unchanged"],
                        color_discrete_map={"Modified": "#3d0000", "Unchanged": "#c6ffc6"}
                    )
                    
                    figure.update_traces(customdata=[["<br>".join(changed)], ["<br>".join(unChanged)]], hovertemplate="%{customdata[0]}")
                    st.plotly_chart(figure)
                    
            with columns[2]:
                st.write("")
                st.write("")
                st.write("")
                subcolumns = st.columns(4)
                for y in range(5):
                    for subcol in subcolumns:
                        with subcol:
                            with st.container(border = True, height = 50):
                                st.write(random.choice(["A", "T", "P", "X", "Z", "E", "K", "L", "V", "Q", " ", " ", " "]))
                        

        elif (page == "Typing Speed Tester"):
            self.speedCheckPage()
            
        elif (page == "File Integrity Tracker"):
            self.fileIntegrityPage()

        elif (page == "Cryptography Puzzles"):
            self.aristocratPage()
        
        else:
            st.title(page)
            st.info("to do.")

    # ------------------ file integrity page -----------------
    
    def fileIntegrityPage(self):
        try: 
            self.fileIntegrityTable.connect()
            column1, column2 = st.columns(2)
            
            # ----------------------- show number of stuff
            with column1:
                st.markdown(f"""
                    <div style="
                        display: inline-block;
                        border: 1px solid rgba(128,128,128,0.5);
                        border-radius: 10px;
                        padding: 25px;
                        padding-top: 10px;
                        padding-bottom: 20px;
                        width: fit-content;
                    ">
                        <span style="font-size: 50px;">{self.fileIntegrityTable.getNumberOfVals()}</span>
                        <br/>
                        <span style="font-size: 12px;">Files Tracked</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
            
            # ----------------------- insert
            with column2:    
                if st.button("Select Files"):
                    files = self.selectFiles()

                    for filePath in files:
                        self.fileIntegrityTable.insert((filePath, self.hashFile(filePath)))
                        
                    st.rerun()
                
                
            # ----------------------- update
            with column2:
                updateHashes = st.button("Update Files", help="Click this button to update and store any changes to all the files")
                if (updateHashes):
                    existingFiles = self.fileIntegrityTable.readAll()
                    for file in existingFiles:
                        self.fileIntegrityTable.update(file[1], "HashValue", self.hashFile(file[1]), "FilePath")
                    st.rerun()
                    
            # ----------------------- delte
                if (st.button("Delete File")):
                    self.chooseFilesToDelete()
                    st.rerun()
                    
        # ----------------------- piechart
            changed = []
            unChanged = []
            for id, filePath, hashVal in self.fileIntegrityTable.readAll():
                if (hashVal == self.hashFile(filePath)):
                    unChanged.append(self.getFileName(filePath))
                else:
                    changed.append(self.getFileName(filePath))
                    
        finally:
            self.fileIntegrityTable.disconnect()
        
        if (changed or unChanged):
            figure = px.pie(
                names=["Modified", "Unchanged"], 
                values=[len(changed), len(unChanged)],
                title="Integrity of Tracked Files",
                color=["Modified", "Unchanged"],
                color_discrete_map={"Modified": "#3d0000", "Unchanged": "#c6ffc6"}
            )
            
            figure.update_traces(customdata=[["<br>".join(changed)], ["<br>".join(unChanged)]], hovertemplate="%{customdata[0]}")
            st.plotly_chart(figure)
            
        if (st.button("Recheck Integrity")):
            st.rerun()

    def hashFile(self, filePath):
        hasher = hashlib.sha256()
        with open(filePath, "rb") as file:
            while chunk := file.read(64 * 1024):
                hasher.update(chunk)

        return hasher.hexdigest() 
    
    def getFileName(self, filePath: str):
        lastBackslash = 0
        for index, letter in enumerate(filePath):
            if (letter == "/"):
                lastBackslash = index
                
        return filePath[lastBackslash+1:]
    
    def selectFiles(self):
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)

        files = filedialog.askopenfilenames(title="Choose files to track")

        root.destroy()
        
        return files
    
    @st.dialog("Choose Files to Delete")
    def chooseFilesToDelete(self):
        fileIntegrityTable = Database("fileIntegrityTable", [("FilePath", "str"), ("HashValue", "str")])
        
        try:
            fileIntegrityTable.connect()
            files = fileIntegrityTable.readAllConditional("FilePath")
            selectedFiles = st.multiselect(
                "Select files to delete",        
                options=files
            )
            if (st.button("Delete Selected Files")):
                for file in selectedFiles:
                    fileIntegrityTable.delete("FilePath", file[0])
                            
                    st.rerun()
        finally:
            fileIntegrityTable.disconnect()


    # ------------------- speed check page -------------------   

    def speedCheckPage(self) -> None:
        st.title("Typing Speed Tester")

        settingCol, countCol = st.columns(2)
        with settingCol:
            mode = st.selectbox("Difficulty", ["easy", "medium", "hard"])
        with countCol:
            words = st.number_input(
                "Number of words", min_value=1, max_value=40, value=12, step=1
            )

        if st.button("Generate Text"):
            st.session_state.speedShowing = self.generateRandText(int(words), mode)
            st.session_state.speedMode = mode
            st.session_state.speedWordCount = int(words)
            st.session_state.speedStarted = None
            st.session_state.speedResult = None
            st.session_state.speedUserEntry = ""

        showing = st.session_state.get("speedShowing")
        if not showing:
            return

        st.subheader("Type the following text")
        st.code(" ".join(showing))

        if st.session_state.get("speedResult") is None:
            if st.session_state.speedStarted is None:
                if st.button("Start Test"):
                    st.session_state.speedStarted = time.time()

            if st.session_state.speedStarted is not None:
                st.caption("Start typing, then select Finish Test when you are done.")
                typedText = st.text_input(
                    "Your text",
                    key="speedUserEntry",
                    on_change=self.speedEntryChanged,
                )
                if typedText:
                    self.showSpeedFeedback(showing, typedText)

                if st.button("Finish Test"):
                    typedText = st.session_state.speedUserEntry
                    if not typedText.strip():
                        st.warning("Enter some text before finishing.")
                    else:
                        self.finishSpeedTest(showing, typedText)
        else:
            self.showSpeedFeedback(showing, st.session_state.speedUserEntry)

        result = st.session_state.get("speedResult")
        if result:
            resultCols = st.columns(3)
            resultCols[0].metric("Raw WPM", result["wpm"][0])
            resultCols[1].metric("Net WPM", result["wpm"][1])
            resultCols[2].metric("Accuracy", f'{result["accuracy"]}%')
            if result["newBest"]:
                st.success("New Personal Best!")

    def speedEntryChanged(self) -> None:
        typedText = st.session_state.speedUserEntry
        typedText = "".join(
            char
            for char in typedText if (char == " " or "A" <= char <= "Z" or "a" <= char <= "z")
        )
        st.session_state.speedUserEntry = typedText

    def finishSpeedTest(self, showing: list[str], typedText: str) -> None:
        endTime = time.time()
        userEntry = typedText.split(" ")
        wpm = self.calculateWpm(
            showing, userEntry, st.session_state.speedStarted, endTime
        )
        accuracy = self.calculateAccuracy(showing, userEntry)
        oldMax = self.saveSpeedTest(
            st.session_state.speedWordCount,
            wpm[0],
            wpm[1],
            accuracy,
            st.session_state.speedMode,
        )
        st.session_state.speedResult = {
            "wpm": wpm,
            "accuracy": accuracy,
            "newBest": not isinstance(oldMax, int) or oldMax < wpm[1],
        }

    def showSpeedFeedback(self, showing: list[str], typedText: str) -> None:
        renderedText = []
        currentWord = ""
        wordIndex = 0
        for char in typedText:
            if char == " ":
                renderedText.append(
                    '<span style="color: #ffffff">&nbsp;</span>'
                )
                wordIndex += 1
                currentWord = ""
                continue

            correct = (
                wordIndex < len(showing)
                and len(currentWord) < len(showing[wordIndex])
                and char == showing[wordIndex][len(currentWord)]
            )
            color = "#ffffff" if correct else "#ff4b4b"
            renderedText.append(
                f'<span style="color: {color}">{char}</span>'
            )
            currentWord += char

        st.markdown("".join(renderedText), unsafe_allow_html=True)

    def generateRandText(self, words: int, mode: str) -> list[str]:
        modeValues = {"easy": (2, 5), "medium": (5, 8), "hard": (8, 20)}
        words = words if 0 < words <= 40 else 12

        text = []
        while (len(text) < words):
            text.append(
                RandomWord()
                .word(
                    word_min_length=modeValues[mode][0],
                    word_max_length=modeValues[mode][1],
                )
                .strip()
                .replace("-", "")
            )
        return text

    def calculateWpm(self, showing: list[str], userEntry: list[str],
        startTime: float, endTime: float,) -> tuple[int, int]:
        
        timeTaken = (endTime - startTime) / 60
        wordsTyped = len(" ".join(userEntry)) / 5
        correctLettersTyped = 0
        for index, word in enumerate(userEntry):
            for index1, char in enumerate(word):
                if (index < len(showing) and index1 < len(showing[index]) and char == showing[index][index1]):
                    correctLettersTyped += 1
        correctLettersTyped += len(userEntry) - 1
        return (
            round(wordsTyped / timeTaken),
            round((correctLettersTyped / 5) / timeTaken),
        )

    def calculateAccuracy(self, showing: list[str], userEntry: list[str]) -> int:
        charsRightTotal = 0
        for index, word in enumerate(userEntry):
            for index1, char in enumerate(word):
                if (
                    index < len(showing)
                    and index1 < len(showing[index])
                    and char == showing[index][index1]
                ):
                    charsRightTotal += 1
        totalChars = len("".join(userEntry))
        return round(charsRightTotal / totalChars * 100) if totalChars else 0

    def saveSpeedTest(
        self, words: int, rawWpm: int, netWpm: int, accuracy: int, mode: str
    ) -> int | None:
        self.speedTestDatabase.connect()
        try:
            previousResults = self.speedTestDatabase.readAll()
            oldMax = max((result[3] for result in previousResults), default=None)
            self.speedTestDatabase.insert(
                (words, rawWpm, netWpm, accuracy, mode)
            )
        finally:
            self.speedTestDatabase.disconnect()
        return oldMax

    # ---------------------------- aristocrat page
    @staticmethod
    @st.cache_resource
    def initializeJava():
        appDirectory = os.path.dirname(os.path.abspath(__file__))
        jarPath = os.path.join(appDirectory, "cryptogram-1.0-SNAPSHOT.jar")
        gsonPath = os.path.join(appDirectory, "gson-2.10.1.jar")

        if (not jpype.isJVMStarted()):
            jpype.startJVM(classpath=[jarPath, gsonPath])

        Quote = jpype.JClass("kozhissery.Quote")
        CipherTextClass = jpype.JClass("kozhissery.CipherText")

        return Quote, CipherTextClass

    def aristocratPage(self):
        Quote, CipherTextClass = self.initializeJava()

        if ("aristocratCipher" not in st.session_state):
            cipherText = CipherTextClass(
                Quote.whoIsJason(),
                random.choice(["hackclub", "codebusters", "mango", "sideswipe", "dune", "winners"]),
            )
            cipherText.makeKey()
            st.session_state.aristocratCipher = cipherText

        cipherText = st.session_state.aristocratCipher
        
        cipherType = st.selectbox("Key type", ["K1", "K2", "K3"])
        cipherFormat = st.selectbox("Format type", ["Aristocrat", "Patristocrat"])
        cipherMode = (cipherType, cipherFormat)
        
        if (st.button("New Problem")):
            self.makeText(Quote, CipherTextClass)
            cipherText = st.session_state.aristocratCipher
        
        if (st.session_state.get("aristocratCipherMode") != cipherMode):
            if (cipherType == "K1"):
                if (cipherFormat == "Aristocrat"):
                    cipherText.aristocratK1()
                else:
                    cipherText.patristocratK1()
            elif (cipherType == "K2"):
                if (cipherFormat == "Aristocrat"):
                    cipherText.aristocratK2()
                else:
                    cipherText.patristocratK2()
            elif (cipherType == "K3"):
                if (cipherFormat == "Aristocrat"):
                    cipherText.aristocratK3()
                else:
                    cipherText.patristocratK3()
            st.session_state.aristocratCipherMode = cipherMode

        ciphered = list(cipherText.getCipheredText())
                
        userEntry = ciphered.copy()
        cipheredTextStr = "".join(str(char) for char in ciphered)
        
        columns = cycle(st.columns(12))
        for index, letter in enumerate(ciphered):
            with next(columns):                
                if (not letter.isspace()):
                    with st.container(border = True, height = 50):
                        st.write(letter)
                else:
                    with st.container(border = False, height = 50):
                        st.empty()
                        
                if(65 <= ord(letter) <= 90 or 97 <= ord(letter) <= 122):
                    userEntry[index] = st.text_input("", key=f"aristocrat-guess-{index}", max_chars=1)
                else:
                    with st.container(width=50, height=68, border=False):
                        pass
        
        with st.container(border=True):
            st.write("Frequency")
            col1, col2, _, _ = st.columns(4)
            with col1:
                letterCol1, frequencyCol1 = st.columns(2)
                with letterCol1:
                    x = 1
                    while (x <= 13):
                        st.write(chr(64 + x))
                        x+=1
                with frequencyCol1:
                    y = 1
                    while (y <= 13):
                        st.write(cipheredTextStr.count(chr(64 + y)))
                        y += 1
                            
            with col2:
                letterCol2, frequencyCol2 = st.columns(2)
                with letterCol2:
                    while (x <= 26):
                        st.write(chr(64 + x))
                        x+=1
                with frequencyCol2:
                    while (y <= 26):
                        st.write((cipheredTextStr).count(chr(64 + y)))
                        y+=1
        
        userEntryStr = "".join(str(char) if str(char).strip() else " " for char in userEntry)
        
        col1, col2 = st.columns(2)
        with (col1):
            subcol1, subcol2 = st.columns(2)
            with subcol1:
                if (st.button("Check Answer")):
                    if (userEntryStr.lower() == str(cipherText.getQuote()).lower()):
                        st.success("Correct")
                    else:
                        st.error("Incorrect")
            with subcol2:
                st.button("Clear", on_click=self.clearEntries, args=(cipheredTextStr,))
        with col2:
            if (st.button("Hint")):
                if ("hintsShown" not in st.session_state):
                    st.session_state.hintsShown = 0
                
                if (st.session_state.hintsShown < 3):
                    indexToShow = random.randint(0, len(ciphered) - 1)
                    while(cipheredTextStr[indexToShow].isspace() or userEntryStr[indexToShow].lower() == cipheredTextStr[indexToShow].lower()):
                        indexToShow = random.randint(0, len(ciphered) - 1)
                    
                    with st.container(border=True):
                        st.write(cipheredTextStr[indexToShow].lower() + " -> " + str(cipherText.getQuote())[indexToShow].lower())
                    
                    st.session_state.hintsShown += 1
                    
                else:
                    with st.container(border=True):
                        st.write("Thats enough hints. You got the rest")
                
    def makeText(self, Quote, CipherTextClass):
        cipherText = CipherTextClass(
            Quote.whoIsJason(),
            random.choice(["hackclub", "codebusters", "mango", "sideswipe", "dune", "winners"]),
        )
        cipherText.makeKey()
        st.session_state.hintsShown = 0
        st.session_state.aristocratCipher = cipherText
        st.session_state.pop("aristocratCipherMode", None)
        
    def clearEntries(self, cipheredTextStr: str):
        for x in range(len(cipheredTextStr) - 1):
            st.session_state[f"aristocrat-guess-{x}"] = ""

        st.rerun()