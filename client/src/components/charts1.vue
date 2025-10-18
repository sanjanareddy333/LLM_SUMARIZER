<template>
    <div class="analytics-dashboard">
      <!-- TOP SECTION: Topics Overview (Constant) -->
      <div class="dashboard-section topics-section">
        <div class="section-title">
          <h5>📊 Conversation Topics</h5>
          <span class="subtitle">Main themes discussed in this conversation</span>
        </div>
        
        <div v-if="extractedTopics.length === 0" class="empty-state-small">
          <p>Start chatting to see topics emerge...</p>
        </div>
        
        <div v-else>
          <!-- Topics Cards Grid -->
          <div class="topics-overview">
            <div 
              v-for="(topic, index) in extractedTopics" 
              :key="index"
              class="topic-card"
              :class="{ active: selectedTopic === index }"
              @click="selectTopic(index)"
              :style="{ borderColor: getTopicColor(index) }"
            >
              <div class="topic-header">
                <div class="topic-icon" :style="{ background: getTopicColor(index) }">
                  {{ index + 1 }}
                </div>
                <div class="topic-info">
                  <div class="topic-name">{{ topic.name }}</div>
                  <div class="topic-meta">
                    {{ topic.sentences.length }} key points • {{ topic.questionCount }} question{{ topic.questionCount > 1 ? 's' : '' }}
                  </div>
                </div>
              </div>
            </div>
          </div>
  
          <!-- Topics Bar Chart -->
          <div class="topics-bar-chart">
            <h6 class="chart-title">📊 Topics by Key Points</h6>
            <div 
              v-for="(topic, index) in extractedTopics" 
              :key="index"
              class="topic-bar-item"
              :class="{ active: selectedTopic === index }"
              @click="selectTopic(index)"
            >
              <div class="bar-info">
                <span class="bar-rank">{{ index + 1 }}</span>
                <span class="bar-topic-name">{{ topic.name }}</span>
              </div>
              <div class="bar-container">
                <div 
                  class="bar-fill" 
                  :style="{ 
                    width: getBarWidth(topic, index) + '%',
                    background: getTopicColor(index)
                  }"
                >
                  <span class="bar-label">{{ topic.sentences.length }} points</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
  
      <!-- MIDDLE SECTION: Individual Word Clouds for Each Topic -->
      <div v-if="extractedTopics.length > 0" class="dashboard-section wordclouds-section">
        <div class="section-title">
          <h5>☁️ Topic Word Clouds</h5>
          <span class="subtitle">Click on any word to see a 5-point summary</span>
        </div>
  
        <div class="wordclouds-grid">
          <!-- Individual Word Cloud for Each Topic -->
          <div 
            v-for="(topic, topicIndex) in extractedTopics"
            :key="'topic-cloud-' + topicIndex"
            class="topic-cloud-card"
            :style="{ borderColor: getTopicColor(topicIndex) }"
          >
            <div class="cloud-header" :style="{ background: getTopicColor(topicIndex) }">
              <h6>{{ topic.name }}</h6>
              <span class="cloud-stats">{{ topic.questionCount }} questions • up to 25 keywords</span>
            </div>
            
            <div class="word-cloud-container">
              <div class="word-cloud">
                <!-- Topic Name (Highlighted/Center) -->
                <div
                  class="cloud-word topic-highlight"
                  :style="{
                    fontSize: '28px',
                    color: getTopicColor(topicIndex),
                    top: '50%',
                    left: '50%',
                    transform: 'translate(-50%, -50%)'
                  }"
                  @click="selectWordForSummary(topic.name, topicIndex)"
                >
                  {{ topic.name }}
                </div>
  
                <!-- Other Keywords from Topic -->
                <div
                  v-for="(word, wordIndex) in topic.wordCloudData"
                  :key="'word-' + topicIndex + '-' + wordIndex"
                  class="cloud-word"
                  :class="{ active: selectedWord === word.text && selectedTopic === topicIndex }"
                  :style="{
                    fontSize: word.size + 'px',
                    color: word.color,
                    top: word.y + 'px',
                    left: word.x + 'px'
                  }"
                  @click="selectWordForSummary(word.text, topicIndex)"
                >
                  {{ word.text }}
                </div>
              </div>
  
              <!-- Summary Panel (shown when word is clicked) -->
              <div v-if="selectedWord && selectedTopic === topicIndex" class="summary-panel">
                <div class="panel-header" :style="{ background: getTopicColor(topicIndex) }">
                  <h6>📝 {{ selectedWord }}</h6>
                  <button @click="clearSelection" class="close-btn">✕</button>
                </div>
                
                <div class="summary-content">
                  <div 
                    v-for="(point, idx) in currentSummaryPoints"
                    :key="'point-' + idx"
                    class="summary-point"
                  >
                    <div class="point-number" :style="{ background: getTopicColor(topicIndex) }">
                      {{ idx + 1 }}
                    </div>
                    <div class="point-text">{{ point }}</div>
                  </div>
                </div>
                
                <div class="panel-footer">
                  <small>{{ currentSummaryPoints.length }} key points from this topic</small>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
  
      <!-- BOTTOM SECTION: Overall Summary (Constant) -->
      <div v-if="messages.length > 0" class="dashboard-section summary-section">
        <div class="section-title">
          <h5>📈 Overall Conversation Summary</h5>
        </div>
  
        <div class="summary-grid">
          <!-- Pie Chart -->
          <div class="summary-card">
            <h6>Message Distribution</h6>
            <div class="pie-chart-container">
              <svg viewBox="0 0 100 100" class="pie-chart">
                <circle
                  cx="50" cy="50" r="40"
                  fill="none"
                  :stroke="getTopicColor(0)"
                  stroke-width="20"
                  :stroke-dasharray="`${userPercentage * 2.513} ${251.3 - userPercentage * 2.513}`"
                  transform="rotate(-90 50 50)"
                />
                <circle
                  cx="50" cy="50" r="40"
                  fill="none"
                  :stroke="getTopicColor(1)"
                  stroke-width="20"
                  :stroke-dasharray="`${aiPercentage * 2.513} ${251.3 - aiPercentage * 2.513}`"
                  :stroke-dashoffset="`${-userPercentage * 2.513}`"
                  transform="rotate(-90 50 50)"
                />
              </svg>
              <div class="pie-legend">
                <div class="legend-item">
                  <span class="legend-color" :style="{ background: getTopicColor(0) }"></span>
                  <span>You: {{ analytics.userMessages }}</span>
                </div>
                <div class="legend-item">
                  <span class="legend-color" :style="{ background: getTopicColor(1) }"></span>
                  <span>AI: {{ analytics.aiMessages }}</span>
                </div>
              </div>
            </div>
          </div>
  
          <!-- Statistics -->
          <div class="summary-card">
            <h6>Key Statistics</h6>
            <div class="stats-list">
              <div class="stat-row">
                <span class="stat-icon">💬</span>
                <span class="stat-text">Total Messages</span>
                <span class="stat-number">{{ messages.length }}</span>
              </div>
              <div class="stat-row">
                <span class="stat-icon">📝</span>
                <span class="stat-text">Total Words</span>
                <span class="stat-number">{{ analytics.totalWords }}</span>
              </div>
              <div class="stat-row">
                <span class="stat-icon">📊</span>
                <span class="stat-text">Topics Covered</span>
                <span class="stat-number">{{ extractedTopics.length }}</span>
              </div>
              <div class="stat-row">
                <span class="stat-icon">⚡</span>
                <span class="stat-text">Key Points</span>
                <span class="stat-number">{{ totalKeyPoints }}</span>
              </div>
            </div>
          </div>
  
          <!-- Topic Summary -->
          <div class="summary-card">
            <h6>Topics Breakdown</h6>
            <div class="topics-list">
              <div 
                v-for="(topic, idx) in extractedTopics"
                :key="'summary-' + idx"
                class="topic-summary-item"
              >
                <span class="topic-dot" :style="{ background: getTopicColor(idx) }"></span>
                <span class="topic-summary-name">{{ topic.name }}</span>
                <span class="topic-summary-count">{{ topic.sentences.length }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <script setup>
  import { ref, computed } from "vue";
  
  const props = defineProps({
    messages: {
      type: Array,
      default: () => []
    }
  });
  
  const selectedTopic = ref(null);
  const selectedWord = ref(null);
  
  const colors = [
    '#667eea', '#f5576c', '#4facfe', '#43e97b', '#fa709a',
    '#feca57', '#48dbfb', '#ff9ff3', '#54a0ff', '#00d2d3'
  ];
  
  // Vibrant keyword colors (expanded for more keywords)
  const keywordColors = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
    '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788',
    '#E63946', '#F77F00', '#06FFA5', '#7209B7', '#4CC9F0',
    '#FB5607', '#FF006E', '#8338EC', '#3A86FF', '#06D6A0',
    '#D90368', '#00BBF9', '#F15BB5', '#00F5FF', '#9B59B6',
    '#E74C3C', '#1ABC9C', '#F39C12', '#8E44AD', '#27AE60'
  ];
  
  function getTopicColor(index) {
    return colors[index % colors.length];
  }
  
  function getKeywordColor(index) {
    return keywordColors[index % keywordColors.length];
  }
  
  function getBarWidth(topic, index) {
    if (extractedTopics.value.length === 0) return 0;
    const maxSentences = Math.max(...extractedTopics.value.map(t => t.sentences.length));
    if (maxSentences === 0) return 0;
    return (topic.sentences.length / maxSentences * 100);
  }
  
  // Analytics
  const analytics = computed(() => {
    if (!props.messages || props.messages.length === 0) {
      return {
        userMessages: 0,
        aiMessages: 0,
        totalWords: 0,
        avgUserWords: 0,
        avgAiWords: 0
      };
    }
  
    const userMsgs = props.messages.filter(m => m.role === 'user');
    const aiMsgs = props.messages.filter(m => m.role === 'assistant');
    
    const userWords = userMsgs.reduce((sum, m) => sum + (m.wordCount || 0), 0);
    const aiWords = aiMsgs.reduce((sum, m) => sum + (m.wordCount || 0), 0);
    
    return {
      userMessages: userMsgs.length,
      aiMessages: aiMsgs.length,
      totalWords: userWords + aiWords,
      avgUserWords: userMsgs.length > 0 ? Math.round(userWords / userMsgs.length) : 0,
      avgAiWords: aiMsgs.length > 0 ? Math.round(aiWords / aiMsgs.length) : 0
    };
  });
  
  // Extract keywords from messages (primarily from AI responses)
  function extractKeywordsFromMessages(messages) {
    const wordFrequency = {};
    const stopWords = new Set(['the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by', 'this', 'that', 'it', 'from', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'can', 'your', 'you', 'i', 'me', 'my', 'we', 'us', 'our', 'their', 'they', 'them', 'what', 'when', 'where', 'who', 'why', 'how', 'some', 'any', 'each', 'every', 'both', 'few', 'more', 'most', 'other', 'such', 'only', 'own', 'same', 'than', 'too', 'very', 'also', 'these', 'those', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'all', 'both', 'each', 'more', 'most', 'other', 'some', 'such', 'only', 'own', 'same', 'than', 'too', 'very']);
    
    messages.forEach(msg => {
      if (!msg.content) return;
      
      // Weight assistant messages higher (AI responses are more informative)
      const weight = msg.role === 'assistant' ? 2 : 1;
      
      const words = msg.content.toLowerCase()
        .replace(/[^\w\s]/g, ' ')
        .split(/\s+/)
        .filter(w => w.length > 3 && !stopWords.has(w)); // Changed from 4 to 3 to get more words
      
      words.forEach(word => {
        wordFrequency[word] = (wordFrequency[word] || 0) + weight;
      });
    });
    
    // Get top keywords - INCREASED to 25 keywords
    const sortedWords = Object.entries(wordFrequency)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 25); // Top 25 keywords per topic
    
    return sortedWords;
  }
  
  // Improved spiral word cloud layout algorithm
  function generateSpiralLayout(words, centerX, centerY, width, height) {
    const positions = [];
    const placed = [];
    
    // LARGER center box for topic name - increased size
    const centerBox = {
      x: centerX - 150,
      y: centerY - 40,
      width: 300,
      height: 80
    };
    
    words.forEach(([word, frequency], index) => {
      const baseFontSize = 13;
      const maxFontSize = 22; // Slightly smaller for more words
      const fontSize = Math.min(maxFontSize, baseFontSize + (frequency * 1.2));
      const wordWidth = word.length * fontSize * 0.6;
      const wordHeight = fontSize * 1.3;
      
      let angle = (index * 0.6); // Tighter angle increment for more words
      let radius = 110; // Start radius from center
      let positioned = false;
      let attempts = 0;
      const maxAttempts = 1000; // More attempts for more words
      
      while (!positioned && attempts < maxAttempts) {
        const x = centerX + Math.cos(angle) * radius - wordWidth / 2;
        const y = centerY + Math.sin(angle) * radius - wordHeight / 2;
        
        // Check boundaries with more padding
        if (x < 20 || x + wordWidth > width - 20 || y < 20 || y + wordHeight > height - 20) {
          angle += 0.2;
          if (angle > Math.PI * 2) {
            angle = 0;
            radius += 15;
          }
          attempts++;
          continue;
        }
        
        // Check if overlaps with center box (with extra padding)
        if (!(x + wordWidth + 15 < centerBox.x || 
              x - 15 > centerBox.x + centerBox.width ||
              y + wordHeight + 15 < centerBox.y ||
              y - 15 > centerBox.y + centerBox.height)) {
          angle += 0.2;
          if (angle > Math.PI * 2) {
            angle = 0;
            radius += 15;
          }
          attempts++;
          continue;
        }
        
        // Check collision with other words (with moderate padding for more words)
        let hasCollision = false;
        for (const box of placed) {
          if (!(x + wordWidth + 12 < box.x || 
                x - 12 > box.x + box.width ||
                y + wordHeight + 12 < box.y ||
                y - 12 > box.y + box.height)) {
            hasCollision = true;
            break;
          }
        }
        
        if (!hasCollision) {
          positions.push({ x, y, word, fontSize });
          placed.push({ x, y, width: wordWidth, height: wordHeight });
          positioned = true;
        } else {
          angle += 0.2; // Faster spiral for more words
          if (angle > Math.PI * 2) {
            angle = 0;
            radius += 15; // Spiral out faster
          }
          attempts++;
        }
      }
    });
    
    return positions;
  }
  
  // Extract topics using Gemini-provided topics
  const extractedTopics = computed(() => {
    if (!props.messages || props.messages.length === 0) return [];
    
    const topicsMap = {};
    
    for (let idx = 0; idx < props.messages.length; idx++) {
      const msg = props.messages[idx];
      
      if (msg.role === 'user') {
        const questionTopic = msg.topic || 'Discussion';
        const qaPair = [msg];
        if (props.messages[idx + 1]?.role === 'assistant') {
          qaPair.push(props.messages[idx + 1]);
        }
        
        let matchedTopicKey = null;
        for (const existingKey in topicsMap) {
          if (areTopicsSimilar(questionTopic, existingKey)) {
            matchedTopicKey = existingKey;
            break;
          }
        }
        
        if (matchedTopicKey) {
          topicsMap[matchedTopicKey].messages.push(...qaPair);
        } else {
          topicsMap[questionTopic] = {
            name: questionTopic,
            messages: qaPair
          };
        }
      }
    }
    
    const topics = Object.values(topicsMap).map((topic, index) => {
      const questionCount = topic.messages.filter(m => m.role === 'user').length;
      const keywords = extractKeywordsFromMessages(topic.messages);
      
      // Generate word cloud layout with spiral algorithm
      const cloudWidth = 700;  // INCREASED width
      const cloudHeight = 500;  // INCREASED height
      const centerX = cloudWidth / 2;
      const centerY = cloudHeight / 2;
      
      const positions = generateSpiralLayout(keywords, centerX, centerY, cloudWidth, cloudHeight);
      
      // Generate word cloud data with colorful keywords
      const wordCloudData = positions.map((pos, idx) => {
        return {
          text: pos.word.charAt(0).toUpperCase() + pos.word.slice(1),
          size: pos.fontSize,
          color: getKeywordColor(idx), // Use vibrant colors
          x: pos.x,
          y: pos.y
        };
      });
      
      return {
        name: topic.name,
        sentences: extractImportantSentences(topic.messages),
        messages: topic.messages,
        questionCount: questionCount,
        wordCloudData: wordCloudData
      };
    });
    
    if (topics.length === 0 && props.messages.length > 0) {
      const userMsgs = props.messages.filter(m => m.role === 'user');
      topics.push({
        name: 'General Discussion',
        sentences: extractImportantSentences(props.messages),
        messages: props.messages,
        questionCount: userMsgs.length,
        wordCloudData: []
      });
    }
    
    return topics;
  });
  
  // Get summary points for selected word
  const currentSummaryPoints = computed(() => {
    if (!selectedWord.value || selectedTopic.value === null) return [];
    
    const topic = extractedTopics.value[selectedTopic.value];
    if (!topic) return [];
    
    const points = topic.sentences.slice(0, 5);
    
    if (points.length < 5 && topic.messages) {
      const additionalPoints = extractKeyPhrasesFromMessages(topic.messages, 5 - points.length);
      points.push(...additionalPoints);
    }
    
    return points.slice(0, 5);
  });
  
  function extractKeyPhrasesFromMessages(messages, count) {
    const phrases = [];
    
    messages.forEach(msg => {
      if (msg.role === 'assistant') {
        const sentences = msg.content
          .split(/[.!?]+/)
          .map(s => s.trim())
          .filter(s => s.length > 40 && s.length < 200);
        
        phrases.push(...sentences);
      }
    });
    
    return phrases.slice(0, count);
  }
  
  function selectWordForSummary(word, topicIndex) {
    selectedWord.value = word;
    selectedTopic.value = topicIndex;
  }
  
  function clearSelection() {
    selectedWord.value = null;
    selectedTopic.value = null;
  }
  
  function areTopicsSimilar(topic1, topic2) {
    if (!topic1 || !topic2) return false;
    
    const t1 = topic1.toLowerCase().trim();
    const t2 = topic2.toLowerCase().trim();
    
    if (t1 === t2) return true;
    if (t1.includes(t2) || t2.includes(t1)) return true;
    
    const variations = {
      'united states': ['usa', 'america', 'us', 'united states of america', 'u.s.', 'u.s.a.'],
      'united kingdom': ['uk', 'britain', 'great britain', 'u.k.'],
      'artificial intelligence': ['ai', 'machine intelligence', 'a.i.'],
      'machine learning': ['ml', 'm.l.'],
      'data science': ['ds', 'd.s.'],
      'computer science': ['cs', 'computing', 'c.s.']
    };
    
    for (const [main, variants] of Object.entries(variations)) {
      if ((t1 === main || variants.includes(t1)) && (t2 === main || variants.includes(t2))) {
        return true;
      }
    }
    
    const words1 = t1.split(/\s+/).filter(w => w.length > 3);
    const words2 = t2.split(/\s+/).filter(w => w.length > 3);
    
    if (words1.length === 0 || words2.length === 0) return false;
    
    const commonWords = words1.filter(w => words2.includes(w));
    const similarity = commonWords.length / Math.min(words1.length, words2.length);
    
    return similarity >= 0.7;
  }
  
  function extractImportantSentences(messages) {
    if (!messages || messages.length === 0) return [];
    
    const sentences = [];
    
    messages.forEach(msg => {
      if (!msg.content) return;
      
      const msgSentences = msg.content
        .split(/[.!?]+/)
        .map(s => s.trim())
        .filter(s => s.length > 30);
      
      msgSentences.forEach(sentence => {
        const importance = calculateSentenceImportance(sentence);
        
        if (importance > 0.3) {
          sentences.push(sentence);
        }
      });
    });
    
    return sentences.slice(0, 10);
  }
  
  function calculateSentenceImportance(sentence) {
    if (!sentence) return 0;
    
    let score = 0;
    
    if (sentence.length > 50) score += 0.2;
    if (sentence.length > 100) score += 0.2;
    
    const definitionPatterns = [
      /is\s+(?:the|a|an)/i,
      /refers\s+to/i,
      /means/i,
      /includes/i,
      /consists\s+of/i,
      /involves/i
    ];
    
    definitionPatterns.forEach(pattern => {
      if (pattern.test(sentence)) score += 0.3;
    });
    
    const meaningfulWords = sentence.match(/\b[A-Z][a-z]+\b|\b\w{8,}\b/g);
    if (meaningfulWords && meaningfulWords.length > 2) score += 0.2;
    
    if (/[:|\-|•]/.test(sentence)) score += 0.1;
    if (/\d+/.test(sentence)) score += 0.1;
    
    return Math.min(score, 1.0);
  }
  
  const totalKeyPoints = computed(() => {
    if (!extractedTopics.value) return 0;
    return extractedTopics.value.reduce((sum, topic) => sum + (topic.sentences?.length || 0), 0);
  });
  
  const userPercentage = computed(() => {
    const total = analytics.value.userMessages + analytics.value.aiMessages;
    return total > 0 ? (analytics.value.userMessages / total * 100) : 50;
  });
  
  const aiPercentage = computed(() => 100 - userPercentage.value);
  
  function selectTopic(index) {
    if (index >= 0 && index < extractedTopics.value.length) {
      selectedTopic.value = index;
      selectedWord.value = extractedTopics.value[index].name;
    }
  }
  </script>
  
  <style scoped>
  .analytics-dashboard {
    display: flex;
    flex-direction: column;
    gap: 12px;
    height: 100%;
    overflow-y: auto;
    padding-right: 4px;
  }
  
  .dashboard-section {
    background: white;
    border-radius: 10px;
    padding: 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  }
  
  .section-title {
    margin-bottom: 12px;
    padding-bottom: 10px;
    border-bottom: 2px solid #f0f0f0;
  }
  
  .section-title h5 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    color: #333;
  }
  
  .subtitle {
    font-size: 11px;
    color: #999;
    display: block;
    margin-top: 3px;
  }
  
  .topics-section {
    flex-shrink: 0;
  }
  
  .topics-overview {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 10px;
    margin-bottom: 16px;
  }
  
  .topic-card {
    padding: 12px;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s;
  }
  
  .topic-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }
  
  .topic-card.active {
    border-width: 3px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  }
  
  .topic-header {
    display: flex;
    align-items: center;
    gap: 10px;
  }
  
  .topic-icon {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-weight: bold;
    font-size: 16px;
    flex-shrink: 0;
  }
  
  .topic-info {
    flex: 1;
  }
  
  .topic-name {
    font-size: 14px;
    font-weight: 600;
    color: #333;
    margin-bottom: 3px;
  }
  
  .topic-meta {
    font-size: 11px;
    color: #999;
  }
  
  .topics-bar-chart {
    margin-top: 20px;
    padding-top: 16px;
    border-top: 2px solid #f0f0f0;
  }
  
  .chart-title {
    margin: 0 0 12px 0;
    font-size: 14px;
    font-weight: 600;
    color: #333;
  }
  
  .topic-bar-item {
    cursor: pointer;
    padding: 10px;
    border-radius: 8px;
    margin-bottom: 10px;
    transition: all 0.2s;
    border: 2px solid transparent;
  }
  
  .topic-bar-item:hover {
    background: #f8f9fa;
    transform: translateX(3px);
  }
  
  .topic-bar-item.active {
    background: #f0f4ff;
    border-color: #667eea;
  }
  
  .bar-info {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 8px;
  }
  
  .bar-rank {
    width: 26px;
    height: 26px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: bold;
    flex-shrink: 0;
  }
  
  .bar-topic-name {
    font-size: 14px;
    font-weight: 600;
    color: #333;
    flex: 1;
  }
  
  .bar-container {
    width: 100%;
    height: 28px;
    background: #f0f0f0;
    border-radius: 14px;
    overflow: hidden;
  }
  
  .bar-fill {
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: flex-end;
    padding-right: 12px;
    transition: width 0.5s ease;
    border-radius: 14px;
    min-width: 80px;
  }
  
  .bar-label {
    color: white;
    font-size: 12px;
    font-weight: 600;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
  }
  
  /* Word Clouds Section */
  .wordclouds-section {
    flex: 1;
    min-height: 500px;
  }
  
  .wordclouds-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(650px, 1fr));
    gap: 16px;
  }
  
  .topic-cloud-card {
    border: 3px solid #e8e8e8;
    border-radius: 12px;
    overflow: hidden;
    background: white;
    transition: all 0.3s;
  }
  
  .topic-cloud-card:hover {
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.12);
    transform: translateY(-2px);
  }
  
  .cloud-header {
    padding: 12px 16px;
    color: white;
  }
  
  .cloud-header h6 {
    margin: 0 0 4px 0;
    font-size: 16px;
    font-weight: 700;
  }
  
  .cloud-stats {
    font-size: 11px;
    opacity: 0.9;
  }
  
  .word-cloud-container {
    display: flex;
    gap: 16px;
    padding: 16px;
  }
  
  .word-cloud {
    flex: 1;
    position: relative;
    background: linear-gradient(135deg, #fafbfc 0%, #f5f7fa 100%);
    border-radius: 8px;
    min-height: 500px;
    height: 500px;
    overflow: hidden;
  }
  
  .cloud-word {
    position: absolute;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.3s ease;
    padding: 5px 12px;
    border-radius: 6px;
    user-select: none;
    white-space: nowrap;
  }
  
  .cloud-word.topic-highlight {
    font-weight: 900;
    text-shadow: 0 3px 10px rgba(0, 0, 0, 0.2);
    z-index: 100;
    padding: 12px 24px;
    background: rgba(255, 255, 255, 0.98);
    border: 3px solid currentColor;
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.15);
    pointer-events: auto;
  }
  
  .cloud-word:not(.topic-highlight):hover {
    transform: scale(1.15);
    text-shadow: 0 3px 8px rgba(0, 0, 0, 0.25);
    z-index: 50;
    background: rgba(255, 255, 255, 0.95);
    box-shadow: 0 3px 10px rgba(0, 0, 0, 0.15);
  }
  
  .cloud-word.active:not(.topic-highlight) {
    background: rgba(255, 255, 255, 0.98);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    transform: scale(1.15);
    z-index: 60;
  }
  
  /* Summary Panel */
  .summary-panel {
    width: 320px;
    background: white;
    border-radius: 10px;
    border: 2px solid #e8e8e8;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    animation: slideIn 0.3s ease-out;
    flex-shrink: 0;
  }
  
  @keyframes slideIn {
    from {
      opacity: 0;
      transform: translateX(20px);
    }
    to {
      opacity: 1;
      transform: translateX(0);
    }
  }
  
  .panel-header {
    color: white;
    padding: 12px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  
  .panel-header h6 {
    margin: 0;
    font-size: 13px;
    font-weight: 600;
  }
  
  .close-btn {
    background: rgba(255, 255, 255, 0.2);
    border: none;
    color: white;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    cursor: pointer;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: background 0.2s;
  }
  
  .close-btn:hover {
    background: rgba(255, 255, 255, 0.3);
  }
  
  .summary-content {
    flex: 1;
    overflow-y: auto;
    padding: 14px;
    max-height: 300px;
  }
  
  .summary-point {
    display: flex;
    gap: 10px;
    margin-bottom: 12px;
    align-items: flex-start;
  }
  
  .point-number {
    width: 26px;
    height: 26px;
    color: white;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 12px;
    font-weight: 700;
    flex-shrink: 0;
  }
  
  .point-text {
    flex: 1;
    font-size: 12px;
    line-height: 1.5;
    color: #333;
  }
  
  .panel-footer {
    padding: 10px 14px;
    background: #f8f9fa;
    border-top: 1px solid #e8e8e8;
    text-align: center;
  }
  
  .panel-footer small {
    color: #666;
    font-size: 10px;
  }
  
  /* Summary Section */
  .summary-section {
    flex-shrink: 0;
  }
  
  .summary-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  
  .summary-card {
    background: linear-gradient(135deg, #f5f7fa 0%, #e8ecf1 100%);
    border-radius: 8px;
    padding: 12px;
  }
  
  .summary-card h6 {
    margin: 0 0 10px 0;
    font-size: 13px;
    font-weight: 600;
    color: #333;
    text-align: center;
  }
  
  .pie-chart-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  
  .pie-chart {
    width: 85px;
    height: 85px;
  }
  
  .pie-legend {
    display: flex;
    gap: 10px;
    font-size: 11px;
  }
  
  .legend-item {
    display: flex;
    align-items: center;
    gap: 5px;
  }
  
  .legend-color {
    width: 12px;
    height: 12px;
    border-radius: 3px;
  }
  
  .stats-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  
  .stat-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
  }
  
  .stat-icon {
    font-size: 15px;
  }
  
  .stat-text {
    flex: 1;
    color: #666;
  }
  
  .stat-number {
    font-weight: 700;
    color: #667eea;
  }
  
  .topics-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  
  .topic-summary-item {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
  }
  
  .topic-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  
  .topic-summary-name {
    flex: 1;
    color: #666;
  }
  
  .topic-summary-count {
    font-weight: 600;
    color: #667eea;
  }
  
  .empty-state-small {
    text-align: center;
    padding: 20px;
    color: #999;
    font-size: 12px;
  }
  
  .analytics-dashboard::-webkit-scrollbar,
  .summary-content::-webkit-scrollbar {
    width: 5px;
    height: 5px;
  }
  
  .analytics-dashboard::-webkit-scrollbar-track,
  .summary-content::-webkit-scrollbar-track {
    background: #f1f1f1;
  }
  
  .analytics-dashboard::-webkit-scrollbar-thumb,
  .summary-content::-webkit-scrollbar-thumb {
    background: #ccc;
    border-radius: 3px;
  }
  
  @media (max-width: 1400px) {
    .summary-grid {
      grid-template-columns: 1fr;
    }
    
    .topics-overview {
      grid-template-columns: 1fr;
    }
    
    .wordclouds-grid {
      grid-template-columns: 1fr;
    }
    
    .word-cloud-container {
      flex-direction: column;
    }
    
    .summary-panel {
      width: 100%;
    }
  }
  </style>