/**
 * Chatbot FAQ UNIKU - JavaScript
 * Pure vanilla JS for the chat interface
 */

// Configuration
const API_BASE_URL = window.location.origin;
const API_CHAT_ENDPOINT = `${API_BASE_URL}/chat`;
const API_HEALTH_ENDPOINT = `${API_BASE_URL}/health`;

// DOM Elements
const chatArea = document.getElementById('chatArea');
const messagesContainer = document.getElementById('messagesContainer');
const messageInput = document.getElementById('messageInput');
const sendButton = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
const welcomeMessage = document.getElementById('welcomeMessage');
const suggestedQuestions = document.getElementById('suggestedQuestions');
const themeToggle = document.getElementById('themeToggle');
const errorToast = document.getElementById('errorToast');
const errorMessage = document.getElementById('errorMessage');

// State
let isLoading = false;
let theme = localStorage.getItem('theme') || 'light';

// Icons
const userIcon = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
    <circle cx="12" cy="7" r="4"/>
</svg>`;

const botIcon = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
    <rect x="3" y="11" width="18" height="10" rx="2"/>
    <circle cx="12" cy="5" r="3"/>
    <line x1="12" y1="8" x2="12" y2="11"/>
    <line x1="9" y1="14" x2="15" y2="14"/>
</svg>`;

// =============================================
// Theme Management
// =============================================

function initTheme() {
    if (theme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.removeAttribute('data-theme');
    }
}

function toggleTheme() {
    theme = theme === 'light' ? 'dark' : 'light';
    localStorage.setItem('theme', theme);
    
    if (theme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
    } else {
        document.documentElement.removeAttribute('data-theme');
    }
}

themeToggle.addEventListener('click', toggleTheme);
initTheme();

// =============================================
// Message Handling
// =============================================

function getCurrentTime() {
    const now = new Date();
    return now.toLocaleTimeString('id-ID', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
}

function hideWelcomeMessage() {
    if (welcomeMessage) {
        welcomeMessage.classList.add('hidden');
    }
}

function createMessageElement(content, isUser, meta = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${isUser ? 'user' : 'bot'}`;
    
    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.innerHTML = isUser ? userIcon : botIcon;
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    const text = document.createElement('div');
    text.className = 'message-text';
    text.textContent = content;
    bubble.appendChild(text);
    
    // Add metadata (time, source, confidence)
    if (!isUser && (meta.time || meta.source || meta.confidence !== undefined)) {
        const metaDiv = document.createElement('div');
        metaDiv.className = 'message-meta';
        
        if (meta.time) {
            const timeSpan = document.createElement('span');
            timeSpan.className = 'message-time';
            timeSpan.textContent = meta.time;
            metaDiv.appendChild(timeSpan);
        }
        
        if (meta.source) {
            const sourceSpan = document.createElement('span');
            sourceSpan.className = 'source-info';
            sourceSpan.textContent = meta.source;
            metaDiv.appendChild(sourceSpan);
        }
        
        if (meta.confidence !== undefined) {
            const confSpan = document.createElement('span');
            confSpan.className = 'confidence';
            confSpan.textContent = `${Math.round(meta.confidence * 100)}%`;
            metaDiv.appendChild(confSpan);
        }
        
        bubble.appendChild(metaDiv);
    }
    
    // For user messages, just show time
    if (isUser && meta.time) {
        const metaDiv = document.createElement('div');
        metaDiv.className = 'message-meta';
        const timeSpan = document.createElement('span');
        timeSpan.className = 'message-time';
        timeSpan.textContent = meta.time;
        metaDiv.appendChild(timeSpan);
        bubble.appendChild(metaDiv);
    }
    
    messageDiv.appendChild(avatar);
    messageDiv.appendChild(bubble);
    
    return messageDiv;
}

function addMessage(content, isUser, meta = {}) {
    hideWelcomeMessage();
    
    const messageElement = createMessageElement(content, isUser, meta);
    messagesContainer.appendChild(messageElement);
    
    // Scroll to bottom
    scrollToBottom();
}

function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
}

// =============================================
// API Communication
// =============================================

async function checkHealth() {
    try {
        const response = await fetch(API_HEALTH_ENDPOINT, {
            method: 'GET',
            headers: { 'Content-Type': 'application/json' }
        });
        return response.ok;
    } catch (error) {
        console.error('Health check failed:', error);
        return false;
    }
}

async function sendMessage(message) {
    if (!message.trim() || isLoading) return;
    
    isLoading = true;
    sendButton.disabled = true;
    messageInput.disabled = true;
    
    const time = getCurrentTime();
    
    // Add user message
    addMessage(message, true, { time });
    
    // Clear input
    messageInput.value = '';
    
    // Show typing indicator
    showTyping();
    
    try {
        const response = await fetch(API_CHAT_ENDPOINT, {
            method: 'POST',
            headers: { 
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                message: message.trim()
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Hide typing indicator
        hideTyping();
        
        // Process and display bot response
        if (data.success) {
            // Get source/category from sources
            let source = null;
            let confidence = null;
            
            if (data.sources && data.sources.length > 0) {
                source = data.sources[0].category || data.sources[0].source || 'FAQ';
                confidence = data.sources[0].score;
            }
            
            addMessage(data.response, false, {
                time: getCurrentTime(),
                source: source,
                confidence: confidence
            });
        } else {
            showError('Maaf, saya tidak dapat memproses pertanyaan Anda saat ini.');
        }
        
    } catch (error) {
        console.error('Chat error:', error);
        hideTyping();
        showError('Terjadi kesalahan koneksi. Silakan coba lagi.');
    } finally {
        isLoading = false;
        sendButton.disabled = false;
        messageInput.disabled = false;
        messageInput.focus();
    }
}

// =============================================
// Typing Indicator
// =============================================

function showTyping() {
    typingIndicator.style.display = 'block';
    scrollToBottom();
}

function hideTyping() {
    typingIndicator.style.display = 'none';
}

// =============================================
// Error Handling
// =============================================

function showError(message) {
    errorMessage.textContent = message;
    errorToast.classList.add('show');
    
    setTimeout(() => {
        errorToast.classList.remove('show');
    }, 4000);
}

// =============================================
// Event Listeners
// =============================================

// Send on Enter key
messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage(messageInput.value);
    }
});

// Send button click
sendButton.addEventListener('click', () => {
    sendMessage(messageInput.value);
});

// Suggested questions (chip clicks)
suggestedQuestions.addEventListener('click', (e) => {
    if (e.target.classList.contains('chip')) {
        const question = e.target.getAttribute('data-question');
        if (question) {
            sendMessage(question);
        }
    }
});

// Auto-resize textarea (if we add textarea later)
messageInput.addEventListener('input', () => {
    // Can add auto-resize logic here if needed
});

// =============================================
// Initial Setup
// =============================================

// Check API health on load
document.addEventListener('DOMContentLoaded', async () => {
    console.log('Chatbot FAQ UNIKU - Initializing...');
    
    // Focus input
    messageInput.focus();
    
    // Check health in background
    const isHealthy = await checkHealth();
    if (!isHealthy) {
        console.warn('API health check failed - server may not be running');
    }
});

// Prevent form submission
document.querySelector('.input-container')?.addEventListener('submit', (e) => {
    e.preventDefault();
});

// Log ready
console.log('✅ Chatbot FAQ UNIKU - Ready!');
