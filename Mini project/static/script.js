
async function sendQuestion() {

    const input = document.getElementById("question");
    const question = input.value.trim();

    if (!question) return;

    const chatBox = document.getElementById("chat-box");

    const welcome = document.querySelector(".welcome");
    if (welcome) welcome.remove();

    addMessage(question, "user-message");

    input.value = "";

    const loading = addMessage("Thinking...", "ai-message");

    try {

        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question: question })
        });

        const data = await response.json();

        loading.remove();

        let answer = data.answer || "No answer received.";

        if (data.documents && data.documents.length > 0) {
            answer += "\n\nRetrieved Documents:\n";

            data.documents.forEach(doc => {
                answer += `${doc.filename} - ${doc.similarity}%\n`;
            });
        }

        addMessage(answer, "ai-message");

    } catch (error) {

        loading.remove();
        addMessage("Unable to connect to MediMind AI.", "ai-message");

    }

    chatBox.scrollTop = chatBox.scrollHeight;
}


function addMessage(text, className) {

    const chatBox = document.getElementById("chat-box");

    const message = document.createElement("div");
    message.className = "message " + className;
    message.textContent = text;

    chatBox.appendChild(message);

    chatBox.scrollTop = chatBox.scrollHeight;

    return message;
}


function newChat() {

    document.getElementById("chat-box").innerHTML = `
        <div class="welcome">
            <h2>Welcome to MediMind AI!</h2>
            <p>Ask me questions about health, nutrition and wellness.</p>
        </div>
    `;

}


async function showDocuments() {

    const container = document.getElementById("document-list");

    container.innerHTML = "Loading documents...";

    try {

        const response = await fetch("/documents");
        const data = await response.json();

        container.innerHTML = "<h3>Available Documents</h3>";

        data.documents.forEach((doc, index) => {
            const item = document.createElement("p");
            item.textContent = `${index + 1}. ${doc}`;
            container.appendChild(item);
        });

        if (data.documents.length === 0) {
            container.textContent = "No documents available.";
        }

    } catch (error) {
        container.textContent = "Unable to load documents.";
    }

}


function showSuggestions() {

    const suggestions = [
        "Why is a balanced diet important?",
        "What are common symptoms of dehydration?",
        "How can I maintain a healthy lifestyle?",
        "Why is vaccination important?"
    ];

    const container = document.getElementById("suggestion-list");

    container.innerHTML = "<h3>Suggested Questions</h3>";

    suggestions.forEach(question => {

        const item = document.createElement("p");
        item.textContent = "• " + question;
        item.style.cursor = "pointer";
        item.style.marginBottom = "8px";

        item.onclick = function () {
            document.getElementById("question").value = question;
        };

        container.appendChild(item);

    });

}
