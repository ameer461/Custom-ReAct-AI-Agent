
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const chatBox = document.getElementById("chat-box");
const welcomeMessage = document.querySelector(".welcome-message");


function addMessage(message, className) {

    const messageDiv = document.createElement("div");

    messageDiv.classList.add("message", className);

    messageDiv.textContent = message;

    chatBox.appendChild(messageDiv);

    chatBox.scrollTop = chatBox.scrollHeight;

    return messageDiv;
}


function addExecutionTrace(steps) {

    if (!steps || steps.length === 0) {
        return;
    }

    const traceContainer = document.createElement("div");
    traceContainer.classList.add("trace-container");

    const heading = document.createElement("h3");
    heading.textContent = "Live Execution Trace";

    traceContainer.appendChild(heading);

    steps.forEach((step, index) => {

        const traceItem = document.createElement("div");
        traceItem.classList.add("trace-item");

        const stepTitle = document.createElement("h4");

        stepTitle.textContent =
            `${index + 1}. ${step.type}`;

        const stepContent = document.createElement("pre");

        stepContent.textContent =
            typeof step.content === "string"
                ? step.content
                : JSON.stringify(step.content, null, 2);

        traceItem.appendChild(stepTitle);
        traceItem.appendChild(stepContent);

        traceContainer.appendChild(traceItem);

    });

    chatBox.appendChild(traceContainer);

    chatBox.scrollTop = chatBox.scrollHeight;
}


async function sendMessage() {

    const question = userInput.value.trim();

    if (question === "") {
        return;
    }

    welcomeMessage.style.display = "none";

    addMessage(question, "user-message");

    userInput.value = "";

    sendBtn.disabled = true;

    const loadingMessage = addMessage(
        "AI Agent is thinking...",
        "ai-message"
    );

    try {

       const response = await fetch("/api/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });

        const data = await response.json();

        loadingMessage.remove();

        // Display execution trace
        addExecutionTrace(data.steps);

        if (!response.ok) {

            addMessage(
                "Error: " + (data.error || "Agent failed"),
                "ai-message"
            );

            if (data.reflection) {

                addMessage(
                    "Reflection: " + data.reflection,
                    "ai-message"
                );

            }

        } else {

            addMessage(data.answer, "ai-message");

        }

    } catch (error) {

        console.error("Frontend Error:", error);

        loadingMessage.textContent =
            "Error: " + error.message;

    } finally {

        sendBtn.disabled = false;

        userInput.focus();

    }
}


sendBtn.addEventListener("click", sendMessage);


userInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendMessage();
    }

});
