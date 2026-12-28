function sendValueToStreamlit(value) {
    window.parent.postMessage(
        {
            isStreamlitMessage: true,
            type: "streamlit:setComponentValue",
            value: value,
            dataType: "json"
        },
        "*"
    );
}

class TypingTest {
    constructor(referenceText) {
        this.referenceText = referenceText;
        this.startTime = null;
        this.input = "";
        this.finished = false;

        this.inputElement = document.getElementById("typing-area");
        this.inputElement.addEventListener("input", () => {
            this.handleInput(this.inputElement.value)
        });
        this.inputElement.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
                event.preventDefault();
                this.finish();
            }
        });
    }

    handleInput(input) {
        if (this.startTime == null){
            this.startTime = performance.now();
        }

        this.input = input;
        
        this.renderText();

        sendValueToStreamlit({
            text: this.input,
            elapsedMs: performance.now() - this.startTime,
            finished: false
        });
    }

    finish() {
        if (this.startTime === null || this.finished) {
            return;
        }

        this.finished = true;
        const elapsedMs = performance.now() - this.startTime;
        this.inputElement.disabled = true;

        sendValueToStreamlit({
            text: this.input,
            elapsedMs: elapsedMs,
            finished: true
        });
    }

    renderText() {
        const display = document.getElementById("display");
        
        display.innerHTML = "";

        for (let x = 0; x < this.input.length; x++){
            const span = document.createElement("span")
            span.textContent = this.input[x];

            if (this.referenceText[x] == this.input[x]){
                span.className = "correct";
            }
            else{
                span.className = "incorrect";
            }

            display.appendChild(span);
        }
    }
}

let typingTest = null;

window.addEventListener("message", (event) => {
    if (event.data.type !== "streamlit:render") {
        return;
    }

    const args = event.data.args;

    if (typingTest === null) {
        typingTest = new TypingTest(args.referenceText);
    } else {
        typingTest.referenceText = args.referenceText;
    }
});

window.parent.postMessage(
    {
        isStreamlitMessage: true,
        type: "streamlit:componentReady",
        apiVersion: 1
    },
    "*"
);

window.parent.postMessage(
    {
        isStreamlitMessage: true,
        type: "streamlit:setFrameHeight",
        height: 180
    },
    "*"
);