from database import Database
from typingTest import typingTest

from wonderwords import RandomWord
from itertools import cycle


import random
import time
import os
import hashlib
import jpype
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
                try:
                    self.fileIntegrityTable.connect()
                    trackedFileCount = self.fileIntegrityTable.getNumberOfVals()
                finally:
                    self.fileIntegrityTable.disconnect()

                st.metric("Files Tracked", trackedFileCount)
                st.caption("Upload files in File Integrity Tracker to recheck their contents.")
                    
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
        uploadedFiles = st.file_uploader(
            "Upload files to track or recheck",
            accept_multiple_files=True,
            key="integrity-file-upload",
        )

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
                
            
            # ----------------------- insert / update
            with column2:    
                if st.button(
                    "Save or update baseline",
                    help="Upload files above, then save their current hashes as the baseline",
                    disabled=not uploadedFiles,
                ):
                    trackedFiles = self.fileIntegrityTable.readAll()
                    filenames = [uploadedFile.name for uploadedFile in uploadedFiles]
                    duplicateNames = {name for name in filenames if filenames.count(name) > 1}
                    trackedByName = {}
                    for trackedFile in trackedFiles:
                        filename = self.getFileName(trackedFile[1])
                        trackedByName.setdefault(filename, []).append(trackedFile)

                    ambiguousNames = {
                        name for name in filenames
                        if len(trackedByName.get(name, [])) > 1
                    }
                    if duplicateNames or ambiguousNames:
                        for name in sorted(duplicateNames | ambiguousNames):
                            st.error(f"Cannot save a baseline for '{name}': filenames must be unique.")
                    else:
                        for uploadedFile in uploadedFiles:
                            fileHash = self.hashFile(uploadedFile.getvalue())
                            matchingFiles = trackedByName.get(uploadedFile.name, [])
                            if matchingFiles:
                                self.fileIntegrityTable.update(
                                    matchingFiles[0][1], "HashValue", fileHash, "FilePath"
                                )
                            else:
                                self.fileIntegrityTable.insert((uploadedFile.name, fileHash))
                    
            # ----------------------- delete
                if st.button("Delete File"):
                    self.chooseFilesToDelete()
                    st.rerun()
                    
            # ----------------------- recheck uploaded files
            changed = []
            unChanged = []
            untracked = []
            trackedFiles = self.fileIntegrityTable.readAll()
            statuses = []
            for uploadedFile in (uploadedFiles or []):
                matchingFiles = [
                    trackedFile for trackedFile in trackedFiles
                    if self.getFileName(trackedFile[1]) == uploadedFile.name
                ]
                if not matchingFiles:
                    untracked.append(uploadedFile.name)
                    status = "Not tracked"
                elif len(matchingFiles) > 1:
                    status = "Ambiguous filename"
                elif self.hashFile(uploadedFile.getvalue()) == matchingFiles[0][2]:
                    unChanged.append(uploadedFile.name)
                    status = "Unchanged"
                else:
                    changed.append(uploadedFile.name)
                    status = "Modified"
                statuses.append({"File": uploadedFile.name, "Status": status})

        finally:
            self.fileIntegrityTable.disconnect()

        if statuses:
            st.dataframe(statuses, hide_index=True)

        if (changed or unChanged):
            figure = px.pie(
                names=["Modified", "Unchanged"], 
                values=[len(changed), len(unChanged)],
                title="Integrity of Tracked Files",
                color=["Modified", "Unchanged"],
                color_discrete_map={"Modified": "#3d0000", "Unchanged": "#c6ffc6"}
            )
            
            figure.update_traces(
                customdata=[["<br>".join(changed)], ["<br>".join(unChanged)]],
                hovertemplate="%{customdata[0]}"
            )
            st.plotly_chart(figure)
            
        if untracked:
            st.info("Not tracked: " + ", ".join(untracked))

    def hashFile(self, fileContent: bytes) -> str:
        return hashlib.sha256(fileContent).hexdigest()
    
    def getFileName(self, filePath: str):
        normalizedPath = filePath.replace("\\", "/")
        lastBackslash = 0
        for index, letter in enumerate(normalizedPath):
            if (letter == "/"):
                lastBackslash = index
                
        return normalizedPath[lastBackslash+1:]
    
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
        if ("speedTestId" not in st.session_state):
            st.session_state.speedTestId = 0

        settingCol, countCol = st.columns(2)
        with settingCol:
            mode = st.selectbox("Difficulty", ["easy", "medium", "hard"])
        with countCol:
            words = st.number_input(
                "Number of words", min_value=1, max_value=40, value=12, step=1
            )

        if (st.button("Generate Text")):
            st.session_state.speedShowing = self.generateRandText(int(words), mode)
            st.session_state.speedMode = mode
            st.session_state.speedWordCount = int(words)
            st.session_state.speedStarted = None
            st.session_state.speedResult = None
            st.session_state.speedUserEntry = ""
            st.session_state.speedTestId += 1

        showing = st.session_state.get("speedShowing")
        if not showing:
            return

        st.subheader("Type the following text")
        st.code(" ".join(showing))
        typingResult = typingTest(
            referenceText=" ".join(showing),
            key=f"typing-test-{st.session_state.speedTestId}",
        )
        st.write()

        if (typingResult["finished"]):
            userEntry = typingResult["text"].split()
            rawWpm, netWpm = self.calculateWpm(
                showing, userEntry, typingResult["elapsedMs"]
            )
            accuracy = self.calculateAccuracy(showing, userEntry)

            if st.session_state.get("savedSpeedTestId") != st.session_state.speedTestId:
                try:
                    self.speedTestDatabase.connect()
                    self.speedTestDatabase.insert((len(showing),rawWpm,netWpm,accuracy,st.session_state.speedMode))
                finally:
                    self.speedTestDatabase.disconnect()
                st.session_state.savedSpeedTestId = st.session_state.speedTestId

            st.write(f"Raw WPM: {rawWpm}")
            st.write(f"Net WPM: {netWpm}")
            st.write(f"Accuracy: {accuracy}")

        if (st.button("Show Past Runs")):
            try:            
                self.speedTestDatabase.connect()
                vals = self.speedTestDatabase.readAll()
                for val in vals:
                    st.write(val)
            finally:
                self.speedTestDatabase.disconnect()
        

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

    def calculateWpm(self, showing: list[str], userEntry: list[str], timeTaken: float,) -> tuple[int, int]:
        wordsTyped = len(" ".join(userEntry)) / 5
        correctLettersTyped = 0
        for index, word in enumerate(userEntry):
            for index1, char in enumerate(word):
                if (index < len(showing) and index1 < len(showing[index]) and char == showing[index][index1]):
                    correctLettersTyped += 1
        correctLettersTyped += len(userEntry) - 1
        return (
            round(wordsTyped * 60_000 / timeTaken),                     # raw
            round((correctLettersTyped / 5) * 60_000 / timeTaken),     # net
        )

    def calculateAccuracy(self, showing: list[str], userEntry: list[str]) -> int:
        charsRightTotal = 0

        for index, word in enumerate(userEntry):
            for index1, char in enumerate(word):
                if (index < len(showing) and index1 < len(showing[index]) and char == showing[index][index1]):
                    charsRightTotal += 1

        totalChars = len("".join(userEntry))
        return round(charsRightTotal / totalChars * 100) if totalChars else 0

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