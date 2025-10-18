<template>
  <div class="analytics-dashboard">
    <!-- TOP SECTION: Topics Overview (Constant) -->
    <div class="dashboard-section topics-section">
      <div class="section-title">
        <h5> 
          <b>Conversation Topics </b>
        </h5>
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
      </div>
    </div>

    <!-- MIDDLE SECTION: Individual Word Cloud for Selected Topic -->
    <div v-if="extractedTopics.length > 0 && selectedTopic !== null" class="dashboard-section wordclouds-section">
      <div class="section-title">
        <h5>☁️ Topic Word Cloud</h5>
        <span class="subtitle">Click on any word to see a 5-point topic summary</span>
      </div>

      <div class="wordclouds-grid">
        <!-- Word Cloud for Selected Topic Only -->
        <div 
          class="topic-cloud-card"
          :style="{ borderColor: getTopicColor(selectedTopic) }"
        >
          <div class="cloud-header" :style="{ background: getTopicColor(selectedTopic) }">
            <h6>{{ extractedTopics[selectedTopic].name }}</h6>
            <span class="cloud-stats">{{ extractedTopics[selectedTopic].questionCount }} questions • up to 25 keywords</span>
          </div>
          
          <div class="word-cloud-container">
            <div 
              :ref="el => wordCloudRefs[`cloud-${selectedTopic}`] = el"
              class="word-cloud"
            ></div>

            <!-- Summary Panel (shown when word is clicked) -->
            <div v-if="selectedWord" class="summary-panel">
              <div class="panel-header" :style="{ background: getTopicColor(selectedTopic) }">
                <h6>📝 {{ extractedTopics[selectedTopic].name }}</h6>
                <button @click="clearSelection" class="close-btn">✕</button>
              </div>
              
              <div class="summary-content">
                <!-- Loading State -->
                <div v-if="isLoadingSummary" class="loading-summary">
                  <div class="spinner"></div>
                  <p>Generating topic summary...</p>
                </div>
                
                <!-- Summary Points -->
                <div v-else>
                  <div 
                    v-for="(point, idx) in currentSummaryPoints"
                    :key="'point-' + idx"
                    class="summary-point"
                  >
                    <div class="point-number" :style="{ background: getTopicColor(selectedTopic) }">
                      {{ idx + 1 }}
                    </div>
                    <div class="point-text">{{ point }}</div>
                  </div>
                </div>
              </div>
              
              <div class="panel-footer">
                <small>5-point summary of this topic</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Message when no topic is selected -->
    <div v-if="extractedTopics.length > 0 && selectedTopic === null" class="dashboard-section empty-section">
      <div class="empty-state">
        <h5>👆 Select a topic above to view its word cloud</h5>
        <p>Click on any topic card to explore the keywords and summaries</p>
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
              <span class="stat-icon">🔹</span>
              <span class="stat-text">Total Messages</span>
              <span class="stat-number">{{ messages.length }}</span>
            </div>
            <div class="stat-row">
              <span class="stat-icon">🔹</span>
              <span class="stat-text">Total Words</span>
              <span class="stat-number">{{ analytics.totalWords }}</span>
            </div>
            <div class="stat-row">
              <span class="stat-icon">🔹</span>
              <span class="stat-text">Topics Covered</span>
              <span class="stat-number">{{ extractedTopics.length }}</span>
            </div>
            <div class="stat-row">
              <span class="stat-icon">🔹</span>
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
import { ref, computed, nextTick, watch } from "vue";
import * as d3 from "d3";
import d3Cloud from "d3-cloud";

const props = defineProps({
  messages: {
    type: Array,
    default: () => []
  }
});

const selectedTopic = ref(null);
const selectedWord = ref(null);
const wordCloudRefs = ref({});
const isLoadingSummary = ref(false);
const generatedSummary = ref([]);

const colors = [
  '#667eea', '#f5576c', '#4facfe', '#43e97b', '#fa709a',
  '#feca57', '#48dbfb', '#ff9ff3', '#54a0ff', '#00d2d3'
];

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

function WordCloud(words, topicIndex, {
  width = 700,
  height = 500,
  maxWords = 25,
  fontFamily = "Arial, sans-serif",
  fontScale = 12,
  padding = 3
} = {}) {
  
  const data = words
    .slice(0, maxWords)
    .map(([key, size]) => ({
      text: key.charAt(0).toUpperCase() + key.slice(1),
      size: size
    }));
  
  const svg = d3.create("svg")
      .attr("width", width)
      .attr("height", height)
      .attr("viewBox", `0 0 ${width} ${height}`)
      .style("max-width", "100%")
      .style("height", "auto");

  const g = svg.append("g")
      .attr("transform", `translate(${width / 2},${height / 2})`);

  return new Promise((resolve) => {
    d3Cloud()
      .size([width - 40, height - 40])
      .words(data)
      .padding(padding)
      .rotate(() => 0)
      .font(fontFamily)
      .fontSize(d => Math.sqrt(d.size) * fontScale)
      .on("end", (words) => {
        g.selectAll("text")
          .data(words)
          .enter()
          .append("text")
          .style("font-size", d => `${d.size}px`)
          .style("font-family", fontFamily)
          .style("font-weight", "700")
          .style("fill", (d, i) => getKeywordColor(i))
          .style("cursor", "pointer")
          .attr("text-anchor", "middle")
          .attr("transform", d => `translate(${d.x},${d.y})`)
          .text(d => d.text)
          .on("click", function(event, d) {
            selectWordForSummary(d.text, topicIndex);
          })
          .on("mouseover", function(event, d) {
            d3.select(this)
              .transition()
              .duration(200)
              .style("font-size", `${d.size * 1.3}px`)
              .style("font-weight", "900");
          })
          .on("mouseout", function(event, d) {
            d3.select(this)
              .transition()
              .duration(200)
              .style("font-size", `${d.size}px`)
              .style("font-weight", "700");
          });
        
        resolve(svg.node());
      })
      .start();
  });
}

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

function extractKeywordsFromMessages(messages) {
  const wordFrequency = {};
  const stopWords = new Set(['the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but', 'in', 'with', 'to', 'for', 'of', 'as', 'by', 'this', 'that', 'it', 'from', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'can', 'your', 'you', 'i', 'me', 'my', 'we', 'us', 'our', 'their', 'they', 'them', 'what', 'when', 'where', 'who', 'why', 'how', 'some', 'any', 'each', 'every', 'both', 'few', 'more', 'most', 'other', 'such', 'only', 'own', 'same', 'than', 'too', 'very', 'also', 'these', 'those', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'all', 'both', 'each', 'more', 'most', 'other', 'some', 'such', 'only', 'own', 'same', 'than', 'too', 'very']);
  
  messages.forEach(msg => {
    if (!msg.content) return;
    
    const weight = msg.role === 'assistant' ? 2 : 1;
    
    const words = msg.content.toLowerCase()
      .replace(/[^\w\s]/g, ' ')
      .split(/\s+/)
      .filter(w => w.length > 3 && !stopWords.has(w));
    
    words.forEach(word => {
      wordFrequency[word] = (wordFrequency[word] || 0) + weight;
    });
  });
  
  const sortedWords = Object.entries(wordFrequency)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 25);
  
  return sortedWords;
}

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
    
    return {
      name: topic.name,
      sentences: extractImportantSentences(topic.messages),
      messages: topic.messages,
      questionCount: questionCount,
      keywords: keywords,
      topicIndex: index
    };
  });
  
  if (topics.length === 0 && props.messages.length > 0) {
    const userMsgs = props.messages.filter(m => m.role === 'user');
    const keywords = extractKeywordsFromMessages(props.messages);
    topics.push({
      name: 'General Discussion',
      sentences: extractImportantSentences(props.messages),
      messages: props.messages,
      questionCount: userMsgs.length,
      keywords: keywords,
      topicIndex: 0
    });
  }
  
  return topics;
});

async function renderWordCloud(topic, topicIndex) {
  const container = wordCloudRefs.value[`cloud-${topicIndex}`];
  if (!container || !topic.keywords || topic.keywords.length === 0) return;
  
  container.innerHTML = "";
  
  const containerWidth = Math.min(container.clientWidth || 700, 800);
  const containerHeight = 500;
  
  try {
    const svgNode = await WordCloud(topic.keywords, topicIndex, {
      width: containerWidth,
      height: containerHeight,
      fontScale: 13,
      padding: 5
    });
    
    if (svgNode) {
      container.appendChild(svgNode);
    }
  } catch (error) {
    console.error('Error rendering word cloud:', error);
  }
}

const currentSummaryPoints = computed(() => {
  if (!selectedWord.value || selectedTopic.value === null) return [];
  
  // Return the Gemini-generated summary
  return generatedSummary.value;
});

async function selectWordForSummary(word, topicIndex) {
  selectedWord.value = word;
  selectedTopic.value = topicIndex;
  isLoadingSummary.value = true;
  generatedSummary.value = [];
  
  try {
    const topic = extractedTopics.value[topicIndex];
    
    // Collect all messages from this topic for context
    const topicMessages = topic.messages
      .map(m => `${m.role === 'user' ? 'User' : 'AI'}: ${m.content}`)
      .join('\n\n');
    
    // Create prompt for Gemini - summarize the TOPIC, not the keyword
    const prompt = `Based on the following conversation about "${topic.name}", provide exactly 5 key summary points that capture the main ideas and important information discussed. Each point should be a clear, concise sentence (20-40 words).

Conversation:
${topicMessages}

Generate 5 numbered summary points about this topic "${topic.name}". Format your response as:
1. [First summary point]
2. [Second summary point]
3. [Third summary point]
4. [Fourth summary point]
5. [Fifth summary point]`;

    // Call Gemini API
    const response = await fetch('http://localhost:5001/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: prompt })
    });
    
    const data = await response.json();
    const aiResponse = data.message || '';
    
    // Parse the response to extract 5 points
    const points = parseAiSummaryPoints(aiResponse);
    generatedSummary.value = points;
    
  } catch (error) {
    console.error('Error generating summary:', error);
    generatedSummary.value = [
      'Unable to generate summary at this time.',
      'Please try again later.',
      'Make sure the backend is running.',
      'Check your connection.',
      'Contact support if the issue persists.'
    ];
  } finally {
    isLoadingSummary.value = false;
  }
}

function parseAiSummaryPoints(aiResponse) {
  // Try to extract numbered points from AI response
  const lines = aiResponse.split('\n').filter(line => line.trim());
  const points = [];
  
  for (const line of lines) {
    // Match patterns like "1. " or "1) " or "1: "
    const match = line.match(/^\d+[\.\):\-]\s*(.+)/);
    if (match && match[1]) {
      points.push(match[1].trim());
    }
  }
  
  // If we got 5 points, return them
  if (points.length >= 5) {
    return points.slice(0, 5);
  }
  
  // Fallback: split by sentences if no numbered format
  if (points.length === 0) {
    const sentences = aiResponse
      .split(/[.!?]+/)
      .map(s => s.trim())
      .filter(s => s.length > 20);
    return sentences.slice(0, 5);
  }
  
  // If we have some points but not 5, pad with generic text
  while (points.length < 5) {
    points.push(`Additional context about this topic (${points.length + 1})`);
  }
  
  return points.slice(0, 5);
}

function clearSelection() {
  selectedWord.value = null;
  generatedSummary.value = [];
  isLoadingSummary.value = false;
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
    selectedWord.value = null;
    
    nextTick(() => {
      const topic = extractedTopics.value[index];
      if (topic) {
        renderWordCloud(topic, index);
      }
    });
  }
}

watch(extractedTopics, (newTopics) => {
  if (newTopics.length > 0 && selectedTopic.value === null) {
    selectTopic(0);
  }
}, { immediate: true });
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

.wordclouds-section {
  flex: 1;
  min-height: 500px;
}

.wordclouds-grid {
  display: flex;
  justify-content: center;
}

.topic-cloud-card {
  border: 3px solid #e8e8e8;
  border-radius: 12px;
  overflow: hidden;
  background: white;
  transition: all 0.3s;
  max-width: 900px;
  width: 100%;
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
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: visible;
}

.word-cloud svg {
  display: block;
  margin: 0 auto;
}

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

.loading-summary {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  gap: 16px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-summary p {
  margin: 0;
  color: #666;
  font-size: 13px;
  font-weight: 500;
}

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

.empty-section {
  min-height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-state {
  text-align: center;
  padding: 40px;
}

.empty-state h5 {
  margin: 0 0 12px 0;
  font-size: 18px;
  color: #667eea;
  font-weight: 600;
}

.empty-state p {
  margin: 0;
  font-size: 14px;
  color: #999;
}

.analytics-dashboard::-webkit-scrollbar,
.summary-content::-webkit-scrollbar {
  width: 10px;
  height: 10px;
}

.analytics-dashboard::-webkit-scrollbar-track,
.summary-content::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 5px;
  margin: 4px 0;
}

.analytics-dashboard::-webkit-scrollbar-thumb,
.summary-content::-webkit-scrollbar-thumb {
  background: #667eea;
  border-radius: 5px;
  transition: background 0.2s;
}

.analytics-dashboard::-webkit-scrollbar-thumb:hover,
.summary-content::-webkit-scrollbar-thumb:hover {
  background: #5568d3;
}

.analytics-dashboard,
.summary-content {
  scrollbar-width: thin;
  scrollbar-color: #667eea #f1f1f1;
}

@media (max-width: 1400px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }
  
  .topics-overview {
    grid-template-columns: 1fr;
  }
  
  .topic-cloud-card {
    max-width: 100%;
  }
  
  .word-cloud-container {
    flex-direction: column;
  }
  
  .summary-panel {
    width: 100%;
  }
}
</style>