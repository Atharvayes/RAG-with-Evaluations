
/* =========================================
   MIDDLE-EARTH AI
   FRONTEND APPLICATION
   RAG INTEGRATED VERSION
========================================= */

document.addEventListener("DOMContentLoaded", () => {

    // =====================================
    // DOM ELEMENTS
    // =====================================

    const messageInput = document.getElementById("messageInput");
    const sendButton = document.getElementById("sendButton");

    const welcomeScreen = document.getElementById("welcomeScreen");
    const messagesContainer = document.getElementById("messagesContainer");

    const loadingIndicator = document.getElementById("loadingIndicator");

    const newChatButton = document.getElementById("newChatButton");
    const chatHistory = document.getElementById("chatHistory");

    const sidebar = document.getElementById("sidebar");
    const openSidebar = document.getElementById("openSidebar");
    const closeSidebar = document.getElementById("closeSidebar");


    // =====================================
    // APPLICATION STATE
    // =====================================

    let conversations = [];
    let activeConversationId = null;
    let isLoading = false;


    // =====================================
    // CONVERSATION MANAGEMENT
    // =====================================

    function createConversation() {

        const conversation = {

            id: crypto.randomUUID(),

            title: "New Conversation",

            messages: [],

            createdAt: new Date()

        };

        conversations.unshift(conversation);

        activeConversationId = conversation.id;

        renderHistory();
        renderMessages();

        return conversation;
    }


    function getActiveConversation() {

        return conversations.find(
            conversation =>
                conversation.id === activeConversationId
        );
    }


    function switchConversation(id) {

        if (isLoading) return;

        activeConversationId = id;

        renderHistory();
        renderMessages();

        closeMobileSidebar();
    }


    function resetConversation() {

        if (isLoading) return;

        createConversation();

        messageInput.value = "";

        autoResizeInput();

        messageInput.focus();
    }


    // =====================================
    // CHAT HISTORY
    // =====================================

    function renderHistory() {

        chatHistory.innerHTML = "";

        if (conversations.length === 0) {

            chatHistory.innerHTML = `
                <div class="empty-history">
                    <i class="fa-regular fa-bookmark"></i>
                    <p>Your chronicles will appear here.</p>
                </div>
            `;

            return;
        }

        conversations.forEach(conversation => {

            const item = document.createElement("div");

            item.className = "history-item";

            if (conversation.id === activeConversationId) {
                item.classList.add("active");
            }

            const icon = document.createElement("i");

            icon.className = "fa-regular fa-message";

            const title = document.createElement("span");

            title.textContent = conversation.title;

            item.appendChild(icon);
            item.appendChild(title);

            item.addEventListener("click", () => {

                switchConversation(conversation.id);

            });

            chatHistory.appendChild(item);

        });

    }


    // =====================================
    // MESSAGE RENDERING
    // =====================================

    function renderMessages() {

        const conversation = getActiveConversation();

        messagesContainer.innerHTML = "";

        if (!conversation || conversation.messages.length === 0) {

            welcomeScreen.classList.remove("hidden");

            return;
        }

        welcomeScreen.classList.add("hidden");

        conversation.messages.forEach(message => {

            appendMessageToDOM(message);

        });

        scrollToBottom();
    }


function appendMessageToDOM(message) {
    const messageElement = document.createElement("div");
    messageElement.className = `message ${message.role}-message`;

    if (message.role === "user") {
        const content = document.createElement("div");
        content.className = "message-content";
        content.textContent = message.content;
        messageElement.appendChild(content);
    } else {
        const avatar = document.createElement("div");
        avatar.className = "assistant-avatar";
        avatar.innerHTML = '<i class="fa-solid fa-book-open"></i>';

        const content = document.createElement("div");
        content.className = "message-content";

        const response = message.content;

        // Structured RAG response
        if (typeof response === "object" && response !== null) {
            renderStructuredResponse(content, response);
        } else {
            const answer = document.createElement("p");
            answer.textContent = response;
            content.appendChild(answer);
        }

        messageElement.appendChild(avatar);
        messageElement.appendChild(content);
    }

    messagesContainer.appendChild(messageElement);
}



function renderStructuredResponse(container, response) {

    // ANSWER
    const answerSection = document.createElement("div");
    answerSection.className = "response-section";

    const answerHeading = document.createElement("h3");
    answerHeading.textContent = "Answer";

    const answerText = document.createElement("p");
    answerText.textContent = response.direct_answer || "";

    answerSection.appendChild(answerHeading);
    answerSection.appendChild(answerText);

    container.appendChild(answerSection);


    // DIRECT QUOTES
    const quotesSection = document.createElement("div");
    quotesSection.className = "response-section";

    const quotesHeading = document.createElement("h3");
    quotesHeading.textContent = "Direct Quotes";

    quotesSection.appendChild(quotesHeading);

    const evidence = response.evidence || [];

    if (evidence.length === 0) {
        const empty = document.createElement("p");
        empty.textContent = "No direct quotations found.";
        quotesSection.appendChild(empty);
    }

    evidence.forEach(item => {
        const quoteCard = document.createElement("div");
        quoteCard.className = "quote-card";

        const quote = document.createElement("blockquote");
        quote.textContent = `"${item.quote || ""}"`;

        const source = document.createElement("div");
        source.className = "quote-source";

        source.textContent =
            `${item.source || "Unknown source"} · ${item.section || "Section unavailable"}`;

        quoteCard.appendChild(quote);
        quoteCard.appendChild(source);

        quotesSection.appendChild(quoteCard);
    });

    container.appendChild(quotesSection);
}


    // function appendMessageToDOM(message) {

    //     const messageElement = document.createElement("div");

    //     messageElement.className = `message ${message.role}`;


    //     // =================================
    //     // ASSISTANT MESSAGE
    //     // =================================

    //     if (message.role === "assistant") {

    //         const avatar = document.createElement("div");

    //         avatar.className = "message-avatar";

    //         const icon = document.createElement("i");

    //         icon.className = "fa-solid fa-ring";

    //         avatar.appendChild(icon);


    //         const content = document.createElement("div");

    //         content.className = "message-content";


    //         const name = document.createElement("div");

    //         name.className = "message-name";

    //         name.textContent = "MIDDLE-EARTH AI";


    //         const text = document.createElement("div");

    //         text.className = "message-text";

    //         // Safely render response as plain text

    //         text.textContent = message.content;


    //         content.appendChild(name);
    //         content.appendChild(text);


    //         // =================================
    //         // CITATIONS
    //         // =================================

    //         if (
    //             Array.isArray(message.citations) &&
    //             message.citations.length > 0
    //         ) {

    //             const sourceContainer =
    //                 document.createElement("div");

    //             sourceContainer.className = "source-container";


    //             const heading = document.createElement("div");

    //             heading.className = "source-heading";

    //             heading.textContent = "ARCHIVE REFERENCES";

    //             sourceContainer.appendChild(heading);


    //             message.citations.forEach(citation => {

    //                 const source = document.createElement("div");

    //                 source.className = "source-item";


    //                 const sourceIcon = document.createElement("i");

    //                 sourceIcon.className = "fa-solid fa-book";


    //                 const label = document.createElement("span");

    //                 let sourceName = "Middle-earth Archive";

    //                 let page = null;


    //                 if (typeof citation === "string") {

    //                     sourceName = citation;

    //                 } else if (
    //                     citation &&
    //                     typeof citation === "object"
    //                 ) {

    //                     sourceName =
    //                         citation.source ||
    //                         citation.filename ||
    //                         citation.file_name ||
    //                         citation.document ||
    //                         citation.title ||
    //                         sourceName;

    //                     page = citation.page;
    //                 }


    //                 label.textContent = page
    //                     ? `${sourceName} · Page ${page}`
    //                     : sourceName;


    //                 source.appendChild(sourceIcon);

    //                 source.appendChild(label);

    //                 sourceContainer.appendChild(source);

    //             });


    //             content.appendChild(sourceContainer);

    //         }


    //         messageElement.appendChild(avatar);

    //         messageElement.appendChild(content);

    //     }


    //     // =================================
    //     // USER MESSAGE
    //     // =================================

    //     else {

    //         const content = document.createElement("div");

    //         content.className = "message-content";


    //         const text = document.createElement("div");

    //         text.className = "message-text";

    //         text.textContent = message.content;


    //         content.appendChild(text);

    //         messageElement.appendChild(content);

    //     }


    //     messagesContainer.appendChild(messageElement);
    // }


    // =====================================
    // ADD MESSAGE
    // =====================================

    function addMessage(role, content, citations = []) {

        const conversation = getActiveConversation();

        if (!conversation) return;


        const message = {

            role: role,

            content: content,

            citations: citations,

            timestamp: new Date()

        };


        conversation.messages.push(message);


        // Generate conversation title

        if (
            role === "user" &&
            conversation.title === "New Conversation"
        ) {

            conversation.title =
                content.length > 35
                    ? content.substring(0, 35) + "..."
                    : content;

            renderHistory();

        }


        welcomeScreen.classList.add("hidden");

        appendMessageToDOM(message);

        scrollToBottom();
    }


    // =====================================
    // LOADING INDICATOR
    // =====================================

    function showLoading() {

        loadingIndicator.classList.remove("hidden");

        scrollToBottom();
    }


    function hideLoading() {

        loadingIndicator.classList.add("hidden");
    }


    // =====================================
    // RAG API INTEGRATION
    // =====================================

    async function callRAGAPI(question, conversationId) {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify({

                message: question,

                conversation_id: conversationId

            })

        });


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.error || "The RAG engine failed."
            );

        }


        if (!data.answer) {

            throw new Error(
                "The RAG engine returned an empty response."
            );

        }


        return data;
    }


    // =====================================
    // SEND MESSAGE
    // =====================================

    async function sendMessage() {

        const question = messageInput.value.trim();

        if (!question || isLoading) return;


        // Create conversation if necessary

        if (!activeConversationId) {

            createConversation();

        }


        const conversationId = activeConversationId;


        // Update UI state

        isLoading = true;

        sendButton.disabled = true;

        messageInput.disabled = true;


        // Render user message

        addMessage("user", question);


        messageInput.value = "";

        autoResizeInput();


        // Show animated loading

        showLoading();


        try {

            // Call actual Flask + RAG backend

            const data = await callRAGAPI(
                question,
                conversationId
            );


            // Hide loading indicator

            hideLoading();


            // Render generated answer and citations

            addMessage(

                "assistant",

                data.answer,

                data.citations || []

            );


            console.log(
                "RAG response metadata:",
                data.metadata
            );


        } catch (error) {

            console.error("RAG API Error:", error);


            hideLoading();


            addMessage(

                "assistant",

                "The archives encountered an error while processing your question.\n\n" +
                error.message

            );

        } finally {

            isLoading = false;

            messageInput.disabled = false;

            sendButton.disabled =
                !messageInput.value.trim();

            messageInput.focus();

        }

    }


    // =====================================
    // INPUT MANAGEMENT
    // =====================================

    function autoResizeInput() {

        messageInput.style.height = "auto";

        messageInput.style.height =
            Math.min(messageInput.scrollHeight, 150) + "px";

    }


    messageInput.addEventListener("input", () => {

        autoResizeInput();

        sendButton.disabled =
            !messageInput.value.trim() || isLoading;

    });


    messageInput.addEventListener("keydown", event => {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            sendMessage();

        }

    });


    sendButton.addEventListener("click", sendMessage);


    // =====================================
    // SUGGESTED QUESTIONS
    // =====================================

    document.querySelectorAll(".suggestion-card").forEach(card => {

        card.addEventListener("click", () => {

            if (isLoading) return;

            const question = card.dataset.question;

            messageInput.value = question;

            sendMessage();

        });

    });


    // =====================================
    // NEW CONVERSATION
    // =====================================

    newChatButton.addEventListener("click", resetConversation);


    // =====================================
    // MOBILE SIDEBAR
    // =====================================

    openSidebar.addEventListener("click", () => {

        sidebar.classList.add("open");

    });


    closeSidebar.addEventListener("click", closeMobileSidebar);


    function closeMobileSidebar() {

        sidebar.classList.remove("open");

    }


    // =====================================
    // SCROLL MANAGEMENT
    // =====================================

    function scrollToBottom() {

        const chatContainer =
            document.querySelector(".chat-container");

        requestAnimationFrame(() => {

            chatContainer.scrollTop =
                chatContainer.scrollHeight;

        });

    }


    // =====================================
    // INITIALIZE APPLICATION
    // =====================================

    createConversation();

    console.log(
        "Middle-earth AI initialized successfully."
    );

    console.log(
        "RAG API endpoint: /api/chat"
    );

});
