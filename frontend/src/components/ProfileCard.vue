<template>
  <div class="profile-card-wrapper" @click.self="closeConfigModal">
    <div class="card-container" :class="{ 'is-flipped': isFlipped }">
      <div class="card-face card-face-front">
        <div class="profile-card">
          <div class="avatar-container">
            <div 
              v-if="config.avatar" 
              class="avatar"
              :style="{ backgroundImage: `url(${config.avatar})` }"
            ></div>
            <div v-else class="avatar default-avatar">
              <span>{{ config.name ? config.name.charAt(0) : 'U' }}</span>
            </div>
          </div>
          
          <h1 class="name">{{ config.name || '用户名' }}</h1>
          
          <p class="title">{{ config.title || '个人描述' }}</p>
          
          <p v-if="config.bio" class="bio">{{ config.bio }}</p>
          
          <div class="social-links-wrapper">
            <div v-if="config.socialLinks && config.socialLinks.length > 0" class="social-links">
              <a 
                v-for="(link, index) in config.socialLinks" 
                :key="index"
                :href="link.url"
                target="_blank"
                rel="noopener noreferrer"
                class="social-link"
              >
                {{ link.name }}
              </a>
            </div>
            
            <button 
              class="more-btn" 
              @click="flipCard"
            >
              更多
            </button>
          </div>
        </div>
      </div>
      
      <div class="card-face card-face-back">
        <div class="back-card">
          <div class="back-header">
            <h2 class="back-title">{{ config.backCardTitle || '更多链接' }}</h2>
            <p class="back-desc" v-if="config.backCardDescription">{{ config.backCardDescription }}</p>
          </div>
          
          <div class="links-grid">
            <div 
              v-for="(link, index) in config.backCardLinks" 
              :key="index"
              class="link-card"
              :class="{ 'clickable': isLinkClickable(link, index), 'last-card': isLastLink(index) }"
              @click="handleLinkClick(link, index)"
            >
              <div class="link-icon" v-if="!isLastLink(index)">
                <span class="icon-text">{{ link.name.charAt(0) }}</span>
              </div>
              <div class="link-icon secret-icon" v-else>
                <span class="icon-text">?</span>
              </div>
              <div class="link-info">
                <h3 class="link-name">{{ link.name }}</h3>
                <p class="link-url" v-if="link.url">{{ link.url }}</p>
                <p class="link-url secret-hint" v-else>点击解锁</p>
              </div>
              <div v-if="isLastLink(index) && secretClickCount > 0" class="click-indicator">
                {{ secretClickCount }}/6
              </div>
            </div>
          </div>
          
          <button 
            class="back-btn" 
            @click="flipBack"
          >
            ← 返回
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showConfigModal" class="modal-overlay" @click.self="closeConfigModal">
      <div class="config-modal">
        <div class="modal-header">
          <h3>配置文件编辑</h3>
          <button class="close-btn" @click="closeConfigModal">×</button>
        </div>
        
        <div class="modal-body">
          <div class="config-info">
            <p>当前配置文件路径：<code>config/config.json</code></p>
          </div>
          
          <div class="editor-container">
            <label class="editor-label">配置内容（JSON格式）：</label>
            <textarea 
              v-model="configContent" 
              class="config-editor"
              placeholder="输入 JSON 配置内容..."
            ></textarea>
            
            <div v-if="saveError" class="error-message">
              {{ saveError }}
            </div>
            
            <div v-if="saveSuccess" class="success-message">
              保存成功！
            </div>
          </div>
        </div>
        
        <div class="modal-footer">
          <button class="cancel-btn" @click="closeConfigModal">取消</button>
          <button class="save-btn" @click="saveConfig" :disabled="isSaving">
            {{ isSaving ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import axios from 'axios'

const props = defineProps({
  config: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['config-updated'])

const isFlipped = ref(false)
const showConfigModal = ref(false)
const secretClickCount = ref(0)
const configContent = ref('')
const saveError = ref('')
const saveSuccess = ref(false)
const isSaving = ref(false)
let lastClickTime = 0
const CLICK_TIMEOUT = 2000

const isLastLink = (index) => {
  return props.config.backCardLinks && index === props.config.backCardLinks.length - 1
}

const isLinkClickable = (link, index) => {
  return !isLastLink(index) && link.url
}

const flipCard = () => {
  isFlipped.value = true
  secretClickCount.value = 0
}

const flipBack = () => {
  isFlipped.value = false
  secretClickCount.value = 0
}

const handleLinkClick = (link, index) => {
  if (isLastLink(index)) {
    const now = Date.now()
    
    if (now - lastClickTime > CLICK_TIMEOUT) {
      secretClickCount.value = 1
    } else {
      secretClickCount.value++
    }
    
    lastClickTime = now
    
    if (secretClickCount.value >= 6) {
      secretClickCount.value = 0
      openConfigModal()
    }
  } else if (link.url) {
    window.open(link.url, '_blank')
  }
}

const openConfigModal = () => {
  saveError.value = ''
  saveSuccess.value = false
  configContent.value = JSON.stringify(props.config, null, 2)
  showConfigModal.value = true
}

const closeConfigModal = () => {
  showConfigModal.value = false
  saveError.value = ''
  saveSuccess.value = false
}

const saveConfig = async () => {
  saveError.value = ''
  saveSuccess.value = false
  
  try {
    const parsedConfig = JSON.parse(configContent.value)
    
    isSaving.value = true
    
    const response = await axios.post('/api/config', parsedConfig)
    
    if (response.data.success) {
      saveSuccess.value = true
      emit('config-updated')
      
      await nextTick()
      setTimeout(() => {
        closeConfigModal()
      }, 1500)
    } else {
      saveError.value = response.data.error || '保存失败'
    }
  } catch (error) {
    if (error instanceof SyntaxError) {
      saveError.value = 'JSON 格式错误，请检查语法'
    } else if (error.response) {
      saveError.value = error.response.data?.error || '服务器错误'
    } else {
      saveError.value = '网络错误，请稍后重试'
    }
  } finally {
    isSaving.value = false
  }
}
</script>

<style scoped>
.profile-card-wrapper {
  perspective: 1000px;
  max-width: 380px;
  width: 100%;
}

.card-container {
  position: relative;
  width: 100%;
  min-height: 480px;
  transform-style: preserve-3d;
  transition: transform 0.8s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.card-container.is-flipped {
  transform: rotateY(180deg);
}

.card-face {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}

.card-face-front {
  transform: rotateY(0deg);
}

.card-face-back {
  transform: rotateY(180deg);
}

.profile-card {
  max-width: 380px;
  width: 100%;
  padding: 28px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 6px 28px rgba(0, 0, 0, 0.08);
  text-align: center;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.profile-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 35px rgba(0, 0, 0, 0.12);
}

.avatar-container {
  margin-bottom: 18px;
}

.avatar {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  margin: 0 auto;
  background-size: cover;
  background-position: center;
  border: 2px solid rgba(255, 255, 255, 0.45);
  box-shadow: 0 3px 16px rgba(0, 0, 0, 0.18);
}

.default-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 36px;
  font-weight: 600;
  color: white;
}

.name {
  font-size: 26px;
  font-weight: 700;
  color: white;
  margin-bottom: 8px;
  text-shadow: 0 2px 8px rgba(0, 0, 0, 0.18);
}

.title {
  font-size: 15px;
  font-weight: 400;
  color: rgba(255, 255, 255, 0.82);
  margin-bottom: 16px;
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.bio {
  font-size: 13px;
  line-height: 1.55;
  color: rgba(255, 255, 255, 0.72);
  margin-bottom: 18px;
  text-align: left;
  padding: 12px;
  background: rgba(255, 255, 255, 0.04);
  border-radius: 10px;
}

.social-links-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.social-links {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.social-link {
  padding: 8px 18px;
  background: rgba(255, 255, 255, 0.12);
  color: white;
  text-decoration: none;
  border-radius: 16px;
  font-size: 13px;
  font-weight: 500;
  transition: all 0.3s ease;
  border: 1px solid rgba(255, 255, 255, 0.18);
}

.social-link:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-1px);
  box-shadow: 0 3px 12px rgba(0, 0, 0, 0.08);
}

.more-btn {
  padding: 10px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.more-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
}

.back-card {
  max-width: 380px;
  width: 100%;
  min-height: 450px;
  padding: 28px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 6px 28px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
}

.back-header {
  text-align: center;
  margin-bottom: 20px;
}

.back-title {
  font-size: 22px;
  font-weight: 700;
  color: white;
  margin-bottom: 8px;
}

.back-desc {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
}

.links-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  flex: 1;
  overflow-y: auto;
  padding-right: 4px;
}

.link-card {
  display: flex;
  align-items: center;
  padding: 14px;
  background: rgba(255, 255, 255, 0.06);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
  position: relative;
}

.link-card.clickable {
  cursor: pointer;
}

.link-card.clickable:hover {
  background: rgba(255, 255, 255, 0.12);
  transform: translateX(4px);
  border-color: rgba(255, 255, 255, 0.2);
}

.link-card.last-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
  border-color: rgba(102, 126, 234, 0.3);
}

.link-card.last-card:hover {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
}

.link-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  margin-right: 14px;
  flex-shrink: 0;
}

.secret-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(245, 87, 108, 0.4);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(245, 87, 108, 0);
  }
}

.icon-text {
  color: white;
  font-size: 18px;
  font-weight: 700;
}

.link-info {
  flex: 1;
  min-width: 0;
}

.link-name {
  font-size: 14px;
  font-weight: 600;
  color: white;
  margin-bottom: 4px;
}

.link-url {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.5);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.secret-hint {
  color: rgba(240, 147, 251, 0.8);
  font-style: italic;
}

.click-indicator {
  position: absolute;
  top: 8px;
  right: 8px;
  background: rgba(245, 87, 108, 0.9);
  color: white;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
}

.back-btn {
  margin-top: 16px;
  padding: 10px 24px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  align-self: center;
}

.back-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(4px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  padding: 20px;
}

.config-modal {
  width: 100%;
  max-width: 600px;
  max-height: 80vh;
  background: rgba(30, 30, 40, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 25px 50px rgba(0, 0, 0, 0.5);
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: white;
}

.close-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  border: none;
  color: white;
  font-size: 20px;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  transition: all 0.2s ease;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.modal-body {
  padding: 20px 24px;
  overflow-y: auto;
  flex: 1;
}

.config-info {
  margin-bottom: 16px;
}

.config-info p {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
  margin: 0;
}

.config-info code {
  background: rgba(102, 126, 234, 0.2);
  padding: 2px 8px;
  border-radius: 4px;
  font-family: monospace;
  color: #a5b4fc;
}

.editor-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 8px;
}

.config-editor {
  width: 100%;
  height: 300px;
  padding: 12px;
  background: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  color: #e2e8f0;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
  line-height: 1.5;
  resize: vertical;
  min-height: 150px;
}

.config-editor:focus {
  outline: none;
  border-color: rgba(102, 126, 234, 0.5);
}

.error-message {
  margin-top: 12px;
  padding: 10px 14px;
  background: rgba(239, 68, 68, 0.15);
  border: 1px solid rgba(239, 68, 68, 0.3);
  border-radius: 8px;
  color: #fca5a5;
  font-size: 13px;
}

.success-message {
  margin-top: 12px;
  padding: 10px 14px;
  background: rgba(34, 197, 94, 0.15);
  border: 1px solid rgba(34, 197, 94, 0.3);
  border-radius: 8px;
  color: #86efac;
  font-size: 13px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.cancel-btn {
  padding: 10px 20px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.8);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.cancel-btn:hover {
  background: rgba(255, 255, 255, 0.15);
}

.save-btn {
  padding: 10px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 8px;
  color: white;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}

.save-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.save-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.links-grid::-webkit-scrollbar {
  width: 4px;
}

.links-grid::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 2px;
}

.links-grid::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
}

.links-grid::-webkit-scrollbar-thumb:hover {
  background: rgba(255, 255, 255, 0.3);
}

@media (max-width: 640px) {
  .card-container {
    min-height: 430px;
  }
  
  .profile-card {
    padding: 22px 18px;
    margin: 0 8px;
    max-width: 340px;
  }
  
  .back-card {
    padding: 22px 18px;
    margin: 0 8px;
    max-width: 340px;
    min-height: 400px;
  }
  
  .avatar {
    width: 75px;
    height: 75px;
  }
  
  .name {
    font-size: 22px;
  }
  
  .title {
    font-size: 14px;
  }
  
  .bio {
    font-size: 12px;
  }
  
  .config-modal {
    max-height: 90vh;
  }
  
  .modal-header,
  .modal-body,
  .modal-footer {
    padding: 16px;
  }
  
  .config-editor {
    height: 200px;
  }
}
</style>
