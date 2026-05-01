<template>
  <div class="message-board">
    <div class="board-container">
      <div class="input-area">
        <input 
          v-model="newMessage" 
          placeholder="写下你想说的话..."
          class="message-input"
          :disabled="isSubmitting"
          @keydown.ctrl.enter="submitMessage"
        />
        
        <button 
          @click="submitMessage" 
          :disabled="isSubmitting || !newMessage.trim()"
          class="submit-btn"
        >
          {{ isSubmitting ? '...' : '发送' }}
        </button>
      </div>
      
      <div v-if="errorMessage" class="error-message">
        {{ errorMessage }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const emit = defineEmits(['message-added'])

const newMessage = ref('')
const isSubmitting = ref(false)
const errorMessage = ref('')

const submitMessage = async () => {
  const content = newMessage.value.trim()
  
  if (!content) {
    errorMessage.value = '留言内容不能为空'
    setTimeout(() => {
      errorMessage.value = ''
    }, 3000)
    return
  }
  
  if (content.length > 200) {
    errorMessage.value = '留言内容不能超过200字'
    setTimeout(() => {
      errorMessage.value = ''
    }, 3000)
    return
  }
  
  isSubmitting.value = true
  errorMessage.value = ''
  
  try {
    const response = await axios.post('/api/messages', {
      content: content
    })
    
    emit('message-added', response.data)
    newMessage.value = ''
    
  } catch (error) {
    errorMessage.value = error.response?.data?.error || '发送失败，请重试'
    setTimeout(() => {
      errorMessage.value = ''
    }, 3000)
  } finally {
    isSubmitting.value = false
  }
}
</script>

<style scoped>
.message-board {
  position: absolute;
  bottom: 20px;
  left: 0;
  right: 0;
  z-index: 20;
  padding: 0 20px;
}

.board-container {
  max-width: 400px;
  margin: 0 auto;
  padding: 12px;
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(15px);
  -webkit-backdrop-filter: blur(15px);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.input-area {
  display: flex;
  gap: 8px;
}

.message-input {
  flex: 1;
  height: 36px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 8px;
  color: white;
  font-size: 13px;
  font-family: inherit;
  transition: all 0.3s ease;
  outline: none;
}

.message-input::placeholder {
  color: rgba(255, 255, 255, 0.45);
}

.message-input:focus {
  background: rgba(255, 255, 255, 0.15);
  border-color: rgba(255, 255, 255, 0.3);
}

.message-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.submit-btn {
  padding: 8px 18px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 3px 12px rgba(102, 126, 234, 0.35);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.45);
}

.submit-btn:active:not(:disabled) {
  transform: translateY(0);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-message {
  margin-top: 8px;
  padding: 6px 10px;
  background: rgba(255, 77, 77, 0.15);
  border: 1px solid rgba(255, 77, 77, 0.35);
  border-radius: 6px;
  color: #ff9999;
  font-size: 12px;
  animation: shake 0.5s ease-in-out;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-4px); }
  75% { transform: translateX(4px); }
}

/* 响应式设计 */
@media (max-width: 640px) {
  .message-board {
    padding: 0 12px;
    bottom: 12px;
  }
  
  .board-container {
    padding: 10px;
  }
  
  .input-area {
    flex-direction: column;
  }
  
  .submit-btn {
    width: 100%;
  }
}
</style>
