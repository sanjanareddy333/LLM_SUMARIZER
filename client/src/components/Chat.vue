<template>
  <div class="chat-container">
    <!-- Chat Header -->
    <div class="chat-header">
      <div class="header-content">
        <div class="bot-avatar">🤖</div>
        <div>
          <h5 class="mb-0">Gemini Assistant</h5>
          <small class="text-muted">{{ messages.length }} messages</small>
        </div>
      </div>
    </div>

    <!-- Messages Area -->
    <div class="messages-area" ref="messagesArea">
      <div
        v-for="(message, index) in messages"
        :key="index"
        :class="['message-wrapper', message.role]"
        :id="'message-' + index"
      >
        <div class="message-content">
          <!-- Avatar -->
          <div class="avatar" :class="message.role">
            <span v-if="message.role === 'user'">👤</span>
            <span v-else>🤖</span>
          </div>

          <!-- Message Bubble -->
          <div class="message-bubble" :class="message.role">
            <div class="message-text">{{ message.content }}</div>
            <div class="message-meta">
              <span class="timestamp">{{ formatTime(message.timestamp) }}</span>
              <span class="word-count">{{ message.wordCount }} words</span>
              <span v-if="message.topic" class="topic-tag">📂 {{ message.topic }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Typing Indicator -->
      <div v-if="isLoading" class="message-wrapper assistant">
        <div class="message-content">
          <div class="avatar assistant">🤖</div>
          <div class="message-bubble assistant">
            <div class="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="messages.length === 0" class="empty-state">
        <div class="empty-icon">💬</div>
        <h5>Start a conversation</h5>
        <p class="text-muted">Type a message below to begin chatting with Gemini</p>
      </div>
    </div>

    <!-- Input Area -->
    <div class="input-area">
      <div class="input-wrapper">
        <input
          v-model="inputText"
          @keyup.enter="sendMessage"
          :disabled="isLoading"
          class="message-input"
          placeholder="Type your message..."
          type="text"
        />
        <button
          @click="sendMessage"
          :disabled="isLoading || !inputText.trim()"
          class="send-button"
        >
          <span v-if="!isLoading">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </span>
          <span v-else class="spinner-border spinner-border-sm"></span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue';

// Reactive data
const messages = ref([
  {
    role: 'assistant',
    content: 'Hello! I\'m Gemini, your AI assistant. How can I help you today?',
    timestamp: new Date(),
    wordCount: 11,
    topic: null
  }
]);
const inputText = ref('');
const isLoading = ref(false);
const messagesArea = ref(null);

// Send message to backend with topic extraction
async function sendMessage() {
  if (!inputText.value.trim() || isLoading.value) return;

  const messageText = inputText.value;
  inputText.value = '';
  isLoading.value = true;

  try {
    // STEP 1: Extract topic from Gemini
    const topicResponse = await fetch('http://localhost:5001/api/extract-topic', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: messageText })
    });
    
    const topicData = await topicResponse.json();
    const topic = topicData.topic || 'Discussion';

    // STEP 2: Add user message with topic
    const userMessage = {
      role: 'user',
      content: messageText,
      timestamp: new Date(),
      wordCount: messageText.split(/\s+/).filter(word => word.length > 0).length,
      topic: topic  // Store topic with message
    };
    
    messages.value.push(userMessage);

    // Scroll to bottom
    scrollToBottom();

    // STEP 3: Get main chat response
    const response = await fetch('http://localhost:5001/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: messageText })
    });

    const data = await response.json();
    const aiResponse = data.message || 'Sorry, I could not process your request.';

    // STEP 4: Add AI response to conversation
    const aiMessage = {
      role: 'assistant',
      content: aiResponse,
      timestamp: new Date(),
      wordCount: aiResponse.split(/\s+/).filter(word => word.length > 0).length,
      topic: null  // AI responses don't need topics
    };

    messages.value.push(aiMessage);

  } catch (error) {
    console.error('Error:', error);
    
    // Add error message
    messages.value.push({
      role: 'assistant',
      content: 'Sorry, I encountered an error connecting to the server. Please try again.',
      timestamp: new Date(),
      wordCount: 12,
      topic: null
    });
  } finally {
    isLoading.value = false;
    scrollToBottom();
  }
}

// Format timestamp
function formatTime(timestamp) {
  return timestamp.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit'
  });
}

// Scroll to bottom of messages
function scrollToBottom() {
  nextTick(() => {
    if (messagesArea.value) {
      messagesArea.value.scrollTop = messagesArea.value.scrollHeight;
    }
  });
}

// Watch for new messages and scroll
watch(() => messages.value.length, () => {
  scrollToBottom();
});

// Export messages for parent component (for analytics)
defineExpose({
  messages
});
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: #ffffff;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e0e0e0;
}

/* Header */
.chat-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 12px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  flex-shrink: 0;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.bot-avatar {
  width: 36px;
  height: 36px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
}

.chat-header h5 {
  font-size: 15px;
  font-weight: 600;
  margin: 0;
}

.chat-header small {
  font-size: 11px;
  opacity: 0.9;
}

/* Messages Area */
.messages-area {
  flex: 1;
  overflow-y: scroll !important;
  padding: 16px;
  background: #f8f9fa;
  scroll-behavior: smooth;
}

.message-wrapper {
  margin-bottom: 16px;
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-content {
  display: flex;
  gap: 10px;
  max-width: 85%;
}

.message-wrapper.user .message-content {
  margin-left: auto;
  flex-direction: row-reverse;
}

/* Avatar */
.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.avatar.user {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.avatar.assistant {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}


/* Message Bubble */
.message-bubble {
  padding: 12px 16px;
  border-radius: 16px;
  position: relative;
}

.message-bubble.user {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-bottom-right-radius: 4px;
}

.message-bubble.assistant {
  background: white;
  color: #333;
  border: 1px solid #e0e0e0;
  border-bottom-left-radius: 4px;
}

.message-text {
  font-size: 14px;
  line-height: 1.5;
  word-wrap: break-word;
  white-space: pre-wrap;
}

.message-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 6px;
  font-size: 11px;
  flex-wrap: wrap;
}

.message-bubble.user .message-meta {
  color: rgba(255, 255, 255, 0.8);
}

.message-bubble.assistant .message-meta {
  color: #999;
}


.timestamp::after {
  content: "•";
  margin-left: 8px;
}

.word-count::after {
  content: "•";
  margin-left: 8px;
}

.topic-tag {
  background: rgba(0, 0, 0, 0.1);
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10px;
  font-weight: 600;
}

.message-bubble.assistant .topic-tag {
  background: #e3f2fd;
  color: #1976d2;
}

/* Typing Indicator */
.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 4px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) {
  animation-delay: -0.32s;
}

.typing-indicator span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes bounce {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-10px);
  }
}

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #999;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state h5 {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 8px;
  color: #666;
}

/* Input Area */
.input-area {
  padding: 12px 16px;
  background: white;
  border-top: 1px solid #e0e0e0;
  flex-shrink: 0;
}

.input-wrapper {
  display: flex;
  gap: 10px;
  align-items: center;
}

.message-input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 24px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.2s;
}

.message-input:focus {
  border-color: #667eea;
}

.message-input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
}

.send-button {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: none;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.send-button:hover:not(:disabled) {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-button:active:not(:disabled) {
  transform: scale(0.95);
}

/* ============================================
   ENHANCED SCROLLBAR STYLING - ALWAYS VISIBLE
   ============================================ */

/* Webkit Scrollbar (Chrome, Safari, Edge, Opera) */
.messages-area::-webkit-scrollbar {
  width: 12px;
}

.messages-area::-webkit-scrollbar-track {
  background: #f1f3f5;
  border-radius: 6px;
  margin: 8px 0;
}

.messages-area::-webkit-scrollbar-thumb {
  background: #667eea;
  border-radius: 6px;
  border: 2px solid #f1f3f5;
  transition: background 0.3s ease;
  min-height: 40px; /* Ensures thumb is always visible */
}

.chat-container {
  display: flex;
  flex-direction: column;
  height: 1500px;
  max-height: 85vh;
  background: #ffffff;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #e0e0e0;
}

.messages-area::-webkit-scrollbar-thumb:hover {
  background: #5568d3;
}

.messages-area::-webkit-scrollbar-thumb:active {
  background: #4557bb;
}

/* Force scrollbar to always be visible */
.messages-area {
  overflow-y: scroll !important;
  scrollbar-width: auto;
  scrollbar-color: #667eea #f1f3f5;
}

/* Responsive */
@media (max-width: 768px) {
  .message-content {
    max-width: 90%;
  }
  
  .avatar {
    width: 32px;
    height: 32px;
    font-size: 16px;
  }
  
  /* Slightly smaller scrollbar on mobile */
  .messages-area::-webkit-scrollbar {
    width: 8px;
  }
}
</style>