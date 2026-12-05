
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

        const response = await fetch("/ask", {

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

        if (!response.ok) {

            addMessage(
                "Error: " + (data.error || "Agent failed"),
                "ai-message"
            );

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
