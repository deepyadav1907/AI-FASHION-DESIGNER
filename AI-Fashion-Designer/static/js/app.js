const state = { conversationId: null, sending: false };

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);

const el = {
    messages: $("#chatMessages"),
    form: $("#chatForm"),
    input: $("#messageInput"),
    send: $("#sendBtn"),
    history: $("#historyList"),
    toast: $("#toast")
};

document.addEventListener("DOMContentLoaded", init);

function init() {
    initChat();
    initQuickCards();
    initSuggestionChips();
    initMobileMenu();
    loadHistory();
}

function initChat() {
    el.form?.addEventListener("submit", (event) => {
        event.preventDefault();
        sendMessage();
    });
    el.input?.addEventListener("input", resizeInput);
    el.input?.addEventListener("keydown", (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
    $("#newChatBtn")?.addEventListener("click", startNewChat);
}

function initQuickCards() {
    $$(".quick-card").forEach((card) => card.addEventListener("click", () => {
        el.input.value = card.dataset.prompt || "";
        resizeInput();
        sendMessage();
    }));
}

function initSuggestionChips() {
    $$(".suggestion-chip").forEach((chip) => chip.addEventListener("click", () => {
        el.input.value = chip.dataset.prompt || "";
        resizeInput();
        sendMessage();
    }));
}

function startNewChat() {
    state.conversationId = null;
    el.input.value = "";
    resizeInput();
    el.messages.innerHTML = welcomeHTML();
    initQuickCards();
    showToast("New chat started.");
}

function welcomeHTML() {
    return `
        <div class="welcome" id="welcomeMessage">
            <div class="welcome-kicker">AI FASHION DESIGNER</div>
            <h1>Find your<br><em>best outfit.</em></h1>
            <p>Tell me your occasion, gender, style, colors, weather, body type or budget. I will suggest a complete outfit using AI.</p>
            <div class="quick-grid">
                <button class="quick-card" data-prompt="College annual day ke liye stylish aur youthful outfit suggest karo. Navy blue aur silver-grey colors use karo."><span>✦</span><strong>College Annual Day</strong><small>Youthful & stylish</small></button>
                <button class="quick-card" data-prompt="Wedding guest ke liye modern Indian outfit suggest karo."><span>◈</span><strong>Wedding Guest</strong><small>Festive & smart</small></button>
                <button class="quick-card" data-prompt="College student ke liye comfortable smart casual outfit suggest karo."><span>◇</span><strong>Smart Casual</strong><small>Everyday style</small></button>
                <button class="quick-card" data-prompt="Party ke liye simple but stylish outfit suggest karo."><span>✧</span><strong>Party Wear</strong><small>Trendy & simple</small></button>
            </div>
        </div>`;
}

async function sendMessage() {
    if (state.sending) return;
    const message = el.input.value.trim();
    if (!message) {
        showToast("Please enter a fashion request.");
        return;
    }

    state.sending = true;
    el.send.disabled = true;
    $("#welcomeMessage")?.remove();
    addMessage("user", message);
    el.input.value = "";
    resizeInput();

    const loader = addLoading("Thinking about your outfit...");
    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message, conversation_id: state.conversationId })
        });
        const data = await response.json().catch(() => ({}));
        loader.remove();

        if (!response.ok || !data.success) {
            addMessage("assistant", data.message || "I could not process that request.");
            return;
        }

        state.conversationId = data.conversation_id;
        addMessage("assistant", data.reply || "No recommendation was returned.");
        loadHistory();
    } catch (error) {
        loader.remove();
        addMessage("assistant", "Server se connection nahi ho pa raha. Please make sure Flask is running.");
    } finally {
        state.sending = false;
        el.send.disabled = false;
        el.input.focus();
        scrollBottom();
    }
}

function addLoading(text) {
    const wrapper = document.createElement("div");
    wrapper.className = "message-wrapper assistant";
    wrapper.innerHTML = `<div class="message-bubble assistant loading-bubble"><div class="loading-dots"><span></span><span></span><span></span></div><div class="loading-text">${escapeHTML(text)}</div></div>`;
    el.messages.appendChild(wrapper);
    scrollBottom();
    return wrapper;
}

function addMessage(role, message) {
    const wrapper = document.createElement("div");
    wrapper.className = `message-wrapper ${role}`;
    const bubble = document.createElement("div");
    bubble.className = `message-bubble ${role}`;
    const text = document.createElement("div");
    text.className = "message-text";
    text.innerHTML = role === "assistant" ? formatMessage(message) : escapeHTML(message).replace(/\n/g, "<br>");
    bubble.appendChild(text);
    wrapper.appendChild(bubble);
    el.messages.appendChild(wrapper);
    scrollBottom();
}

function formatMessage(message) {
    return escapeHTML(message || "")
        .replace(/^OUTFIT RECOMMENDATION$/gim, "<h3>Outfit Recommendation</h3>")
        .replace(/^WHY IT WORKS$/gim, "<h3>Why It Works</h3>")
        .replace(/^STYLING TIP$/gim, "<h3>Styling Tip</h3>")
        .replace(/^([A-Za-z &]+):/gm, "<strong>$1:</strong>")
        .replace(/\n/g, "<br>");
}

async function loadHistory() {
    try {
        const response = await fetch("/api/conversations");
        const data = await response.json();
        el.history.innerHTML = "";
        (data.conversations || []).forEach((item) => {
            const button = document.createElement("button");
            button.className = "history-item";
            button.textContent = item.title;
            button.title = item.title;
            button.addEventListener("click", () => openConversation(item.id));
            el.history.appendChild(button);
        });
    } catch (error) {
        console.error(error);
    }
}

async function openConversation(id) {
    try {
        const response = await fetch(`/api/conversations/${id}`);
        const data = await response.json();
        if (!data.success) return;
        state.conversationId = id;
        el.messages.innerHTML = "";
        (data.conversation.messages || []).forEach((item) => addMessage(item.role, item.message));
        closeSidebar();
    } catch (error) {
        showToast("Could not open chat.");
    }
}

function initMobileMenu() {
    $("#menuBtn")?.addEventListener("click", () => $("#sidebar")?.classList.toggle("open"));
}

function closeSidebar() {
    $("#sidebar")?.classList.remove("open");
}

function resizeInput() {
    el.input.style.height = "auto";
    el.input.style.height = `${Math.min(el.input.scrollHeight, 150)}px`;
}

function scrollBottom() {
    el.messages.scrollTop = el.messages.scrollHeight;
}

function showToast(message) {
    el.toast.textContent = message;
    el.toast.classList.add("show");
    setTimeout(() => el.toast.classList.remove("show"), 2200);
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, (char) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
    }[char]));
}
