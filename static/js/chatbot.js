// ===================================
// THREADX CHATBOT JAVASCRIPT
// ===================================

class ThreadxChatbot {
    constructor() {
        this.isOpen = false;
        this.isTyping = false;
        this.init();
    }

    init() {
        this.createChatbotHTML();
        this.bindEvents();
        this.displayGreeting();
    }

    createChatbotHTML() {
        const chatbotHTML = `
            <div class="chatbot-container">
                <div class="chatbot-window" id="chatWindow">
                    <div class="chatbot-header">
                        <span> Threadx Sustainability Assistant</span>
                        <button class="chatbot-close" id="closeChat">×</button>
                    </div>
                    
                    <div class="chatbot-messages" id="chatMessages"></div>
                    
                    <div class="chatbot-quick-actions" id="quickActions">
                        <button class="chatbot-quick-btn" data-query="Show Products">Show Products</button>
                        <button class="chatbot-quick-btn" data-query="How Tokens Work">How Tokens Work</button>
                        <button class="chatbot-quick-btn" data-query="Why Sustainability Matters">Why Sustainability Matters</button>
                        <button class="chatbot-quick-btn" data-query="How Threadx Works">How Threadx Works</button>
                    </div>
                    
                    <div class="chatbot-input-container">
                        <input type="text" class="chatbot-input" id="chatInput" placeholder="Ask about sustainability..." maxlength="200">
                        <button class="chatbot-send" id="sendBtn">
                            <svg viewBox="0 0 24 24">
                                <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
                            </svg>
                        </button>
                    </div>
                </div>
                
                <button class="chatbot-button" id="chatButton">
                    <svg viewBox="0 0 24 24">
                        <path d="M20 2H4c-1.1 0-2 .9-2 2v18l4-4h14c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
                    </svg>
                </button>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', chatbotHTML);
    }

    bindEvents() {
        // Chat button toggle
        document.getElementById('chatButton').addEventListener('click', () => this.toggleChat());
        
        // Close chat
        document.getElementById('closeChat').addEventListener('click', () => this.closeChat());
        
        // Send message
        document.getElementById('sendBtn').addEventListener('click', () => this.sendMessage());
        
        // Enter key to send
        document.getElementById('chatInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        // Quick action buttons
        document.querySelectorAll('.chatbot-quick-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const query = btn.getAttribute('data-query');
                document.getElementById('chatInput').value = query;
                this.sendMessage();
            });
        });
    }

    toggleChat() {
        const chatWindow = document.getElementById('chatWindow');
        this.isOpen = !this.isOpen;
        
        if (this.isOpen) {
            chatWindow.classList.add('active');
            document.getElementById('chatInput').focus();
        } else {
            chatWindow.classList.remove('active');
        }
    }

    closeChat() {
        const chatWindow = document.getElementById('chatWindow');
        this.isOpen = false;
        chatWindow.classList.remove('active');
    }

    displayGreeting() {
        const greeting = "Hello! I'm the Threadx Sustainability Assistant. I can help you learn about eco-friendly fashion, our return system, or recommend products. How can I assist you today?";
        this.displayBotMessage(greeting);
    }

    async sendMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        
        if (!message || this.isTyping) return;
        
        // Clear input and display user message
        input.value = '';
        this.displayUserMessage(message);
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            
            // Hide typing indicator
            this.hideTypingIndicator();
            
            // Display bot response
            if (data.reply) {
                this.displayBotMessage(data.reply);
            } else {
                this.displayBotMessage("I apologize, but I'm having trouble processing your request right now. Please try again.");
            }
            
        } catch (error) {
            console.error('Chatbot error:', error);
            this.hideTypingIndicator();
            this.displayBotMessage("I'm experiencing some technical difficulties. Please try again later.");
        }
    }

    displayUserMessage(message) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageElement = document.createElement('div');
        messageElement.className = 'chatbot-message user';
        messageElement.textContent = message;
        messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }

    displayBotMessage(message) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageElement = document.createElement('div');
        messageElement.className = 'chatbot-message bot';
        
        // Handle newlines and format the message
        const formattedMessage = message.replace(/\n/g, '<br>');
        messageElement.innerHTML = formattedMessage;
        
        messagesContainer.appendChild(messageElement);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        this.isTyping = true;
        const messagesContainer = document.getElementById('chatMessages');
        const typingElement = document.createElement('div');
        typingElement.className = 'chatbot-typing';
        typingElement.id = 'typingIndicator';
        typingElement.innerHTML = `
            <div class="chatbot-typing-dot"></div>
            <div class="chatbot-typing-dot"></div>
            <div class="chatbot-typing-dot"></div>
        `;
        messagesContainer.appendChild(typingElement);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    scrollToBottom() {
        const messagesContainer = document.getElementById('chatMessages');
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    // Utility function to sanitize input
    sanitizeInput(input) {
        const div = document.createElement('div');
        div.textContent = input;
        return div.innerHTML;
    }
}

// Initialize chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.threadxChatbot = new ThreadxChatbot();
});

// Make chatbot globally accessible for debugging
window.ThreadxChatbot = ThreadxChatbot;
