<script setup>
import { ref, onMounted } from 'vue';
import Chart from "./components/Charts.vue";
import Chat from "./components/Chat.vue";

const message = "LLM Chat Summarizer";
const chatRef = ref(null);
const conversationMessages = ref([]);

// Update conversation messages from chat component
function updateMessages() {
  if (chatRef.value && chatRef.value.messages) {
    conversationMessages.value = chatRef.value.messages;
  }
}

// Poll for updates (or you can use event emitters)
onMounted(() => {
  setInterval(updateMessages, 500);
});
</script>

<template>
  <div class="container-fluid">
    <div class="row">
      <div class="col">
        <div class="header-section">
          <h1 class="main-title">{{ message }}</h1>
          <p class="subtitle">Visualize and analyze your AI conversations in real-time</p>
        </div>
      </div>
    </div>
    
    <hr class="divider" />
    
    <div class="row g-4">
      <div class="col-lg-6">
        <div class="section-card">
          <div class="section-header">
            <h3>💬 Conversation</h3>
            <span class="badge bg-primary">{{ conversationMessages.length }} messages</span>
          </div>
          <Chat ref="chatRef" />
        </div>
      </div>
      
      <div class="col-lg-6">
        <div class="section-card">
          <div class="section-header">
            <h3>📊 Analytics</h3>
            <span class="badge bg-success">Live Updates</span>
          </div>
          <Chart :messages="conversationMessages" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.container-fluid {
  padding: 20px;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
}

.header-section {
  text-align: center;
  padding: 30px 0 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}

.main-title {
  font-size: 36px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 10px;
}

.subtitle {
  color: #666;
  font-size: 16px;
  margin: 0;
}

.divider {
  border: none;
  height: 2px;
  background: linear-gradient(90deg, transparent, #667eea, transparent);
  margin: 20px 0;
}

.section-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  height: 100%;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 2px solid #f0f0f0;
}

.section-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.badge {
  font-size: 12px;
  padding: 6px 12px;
  border-radius: 20px;
}

.row.g-4 {
  margin: 0 -8px;
}

.row.g-4 > [class*='col-'] {
  padding: 0 8px;
}

@media (max-width: 991px) {
  .main-title {
    font-size: 28px;
  }
  
  .section-card {
    margin-bottom: 20px;
  }
}
</style>