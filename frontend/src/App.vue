<template>
  <div class="app-container">
    <!-- 背景图片层 -->
    <div 
      v-if="config.backgroundImage" 
      class="background-image"
      :style="{ backgroundImage: `url(${config.backgroundImage})` }"
    ></div>
    
    <!-- 粒子动画背景 -->
    <ParticleBackground :particleCount="50" :color="config.particleColor || '#ffffff'" />
    
    <!-- 弹幕展示区域 -->
    <Danmaku :messages="messages" :height="33" :latest-message="latestMessage" />
    
    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 个人信息卡片 -->
      <ProfileCard :config="config" @config-updated="onConfigUpdated" />
    </div>
    
    <!-- 留言板 -->
    <MessageBoard @message-added="onMessageAdded" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import ParticleBackground from './components/ParticleBackground.vue'
import ProfileCard from './components/ProfileCard.vue'
import MessageBoard from './components/MessageBoard.vue'
import Danmaku from './components/Danmaku.vue'

// 配置数据
const config = ref({
  avatar: '',
  name: '用户名',
  title: '个人描述',
  bio: '个人简介',
  backgroundImage: '',
  particleColor: '#ffffff'
})

// 留言列表
const messages = ref([])
const latestMessage = ref(null)

// 加载配置
const loadConfig = async () => {
  try {
    const response = await axios.get('/api/config')
    config.value = response.data
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

// 加载留言
const loadMessages = async () => {
  try {
    const response = await axios.get('/api/messages')
    messages.value = response.data
  } catch (error) {
    console.error('加载留言失败:', error)
  }
}

// 新留言添加时触发
const onMessageAdded = (newMessage) => {
  messages.value.push(newMessage)
  latestMessage.value = { ...newMessage, _timestamp: Date.now() }
}

// 配置更新后触发
const onConfigUpdated = () => {
  loadConfig()
}

onMounted(() => {
  loadConfig()
  loadMessages()
})
</script>

<style scoped>
.app-container {
  width: 100%;
  height: 100%;
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.background-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  filter: blur(20px);
  opacity: 0.3;
  z-index: 0;
}

.main-content {
  position: relative;
  z-index: 10;
  width: 100%;
  height: 100%;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 60px;
  padding-bottom: 140px;
  padding-left: 20px;
  padding-right: 20px;
  box-sizing: border-box;
  overflow-y: auto;
}

.main-content::-webkit-scrollbar {
  width: 4px;
}

.main-content::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
}

.main-content::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
}
</style>
