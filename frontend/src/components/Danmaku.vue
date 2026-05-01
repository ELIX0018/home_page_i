<template>
  <div class="danmaku-container" :style="{ height: heightPercent + '%' }">
    <canvas ref="canvas" class="danmaku-canvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'

const canvas = ref(null)
let animationId = null
let ctx = null
let danmakuList = []
let activeDanmaku = []

const props = defineProps({
  messages: {
    type: Array,
    default: () => []
  },
  height: {
    type: Number,
    default: 33
  },
  latestMessage: {
    type: Object,
    default: null
  }
})

const heightPercent = ref(props.height)

// 弹幕类
class Danmaku {
  constructor(text, canvasWidth, canvasHeight) {
    this.text = text
    this.x = canvasWidth
    this.y = Math.random() * (canvasHeight - 40) + 20
    this.speed = Math.random() * 2 + 2
    this.fontSize = Math.random() * 10 + 16
    this.color = `rgba(255, 255, 255, ${Math.random() * 0.5 + 0.5})`
    this.width = this.calculateWidth(text)
    this.isActive = true
  }

  calculateWidth(text) {
    return text.length * (this.fontSize * 0.6)
  }

  update() {
    this.x -= this.speed
    if (this.x + this.width < 0) {
      this.isActive = false
    }
  }

  draw(context) {
    context.font = `${this.fontSize}px sans-serif`
    context.fillStyle = this.color
    context.globalAlpha = 0.9
    context.shadowColor = 'rgba(0, 0, 0, 0.5)'
    context.shadowBlur = 4
    context.shadowOffsetX = 1
    context.shadowOffsetY = 1
    context.fillText(this.text, this.x, this.y)
    context.globalAlpha = 1
    context.shadowBlur = 0
    context.shadowOffsetX = 0
    context.shadowOffsetY = 0
  }
}

// 初始化画布
const initCanvas = () => {
  const canvasEl = canvas.value
  if (!canvasEl) return
  
  const container = canvasEl.parentElement
  canvasEl.width = container.clientWidth
  canvasEl.height = container.clientHeight
}

// 动画循环
const animate = () => {
  const canvasEl = canvas.value
  if (!canvasEl || !ctx) {
    animationId = requestAnimationFrame(animate)
    return
  }
  
  // 清除画布
  ctx.clearRect(0, 0, canvasEl.width, canvasEl.height)
  
  // 更新和绘制活跃弹幕
  activeDanmaku = activeDanmaku.filter(danmaku => {
    if (!danmaku.isActive) return false
    danmaku.update()
    danmaku.draw(ctx)
    return true
  })
  
  animationId = requestAnimationFrame(animate)
}

// 添加新弹幕
const addDanmaku = (message) => {
  const canvasEl = canvas.value
  if (!canvasEl || !message || !message.content) return
  
  const danmaku = new Danmaku(
    message.content,
    canvasEl.width,
    canvasEl.height
  )
  activeDanmaku.push(danmaku)
}

// 初始化时添加所有留言（随机延迟）
const initDanmakuFromMessages = () => {
  if (!props.messages || props.messages.length === 0) return
  
  props.messages.forEach((message, index) => {
    setTimeout(() => {
      addDanmaku(message)
    }, index * 2000) // 每个弹幕间隔2秒
  })
}

watch(() => props.messages, (newMessages, oldMessages) => {
  if (newMessages.length > oldMessages.length) {
    const newMessage = newMessages[newMessages.length - 1]
    if (newMessage) {
      addDanmaku(newMessage)
    }
  }
}, { deep: true })

watch(() => props.latestMessage, (newMsg) => {
  if (newMsg && newMsg.content) {
    addDanmaku(newMsg)
  }
})

onMounted(async () => {
  await nextTick()
  
  const canvasEl = canvas.value
  if (!canvasEl) return
  
  ctx = canvasEl.getContext('2d')
  initCanvas()
  animate()
  initDanmakuFromMessages()
  
  window.addEventListener('resize', () => {
    initCanvas()
  })
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  window.removeEventListener('resize', initCanvas)
})
</script>

<style scoped>
.danmaku-container {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 5;
  pointer-events: none;
  overflow: hidden;
}

.danmaku-canvas {
  width: 100%;
  height: 100%;
  display: block;
}
</style>
