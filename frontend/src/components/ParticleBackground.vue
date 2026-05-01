<template>
  <canvas ref="canvas" class="particle-canvas"></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'

const canvas = ref(null)
let animationId = null
let particles = []
let ctx = null

const props = defineProps({
  particleCount: {
    type: Number,
    default: 50
  },
  color: {
    type: String,
    default: '#ffffff'
  },
  speed: {
    type: Number,
    default: 1
  },
  connectionDistance: {
    type: Number,
    default: 150
  }
})

// 粒子类
class Particle {
  constructor(canvasWidth, canvasHeight, color, speed) {
    this.x = Math.random() * canvasWidth
    this.y = Math.random() * canvasHeight
    this.vx = (Math.random() - 0.5) * speed
    this.vy = (Math.random() - 0.5) * speed
    this.radius = Math.random() * 2 + 1
    this.color = color
    this.opacity = Math.random() * 0.5 + 0.3
  }

  update(canvasWidth, canvasHeight) {
    this.x += this.vx
    this.y += this.vy
    
    // 边界反弹
    if (this.x < 0 || this.x > canvasWidth) this.vx *= -1
    if (this.y < 0 || this.y > canvasHeight) this.vy *= -1
  }

  draw(context) {
    context.beginPath()
    context.arc(this.x, this.y, this.radius, 0, Math.PI * 2)
    context.fillStyle = this.color
    context.globalAlpha = this.opacity
    context.fill()
    context.globalAlpha = 1
  }
}

// 初始化粒子
const initParticles = () => {
  const canvasEl = canvas.value
  if (!canvasEl) return
  
  particles = []
  for (let i = 0; i < props.particleCount; i++) {
    particles.push(new Particle(canvasEl.width, canvasEl.height, props.color, props.speed))
  }
}

// 绘制连接线
const drawConnections = () => {
  if (!ctx) return
  
  for (let i = 0; i < particles.length; i++) {
    for (let j = i + 1; j < particles.length; j++) {
      const dx = particles[i].x - particles[j].x
      const dy = particles[i].y - particles[j].y
      const distance = Math.sqrt(dx * dx + dy * dy)
      
      if (distance < props.connectionDistance) {
        ctx.beginPath()
        ctx.strokeStyle = props.color
        ctx.globalAlpha = 1 - distance / props.connectionDistance
        ctx.lineWidth = 0.5
        ctx.moveTo(particles[i].x, particles[i].y)
        ctx.lineTo(particles[j].x, particles[j].y)
        ctx.stroke()
        ctx.globalAlpha = 1
      }
    }
  }
}

// 动画循环
const animate = () => {
  const canvasEl = canvas.value
  if (!canvasEl || !ctx) return
  
  // 清除画布
  ctx.clearRect(0, 0, canvasEl.width, canvasEl.height)
  
  // 更新和绘制粒子
  particles.forEach(particle => {
    particle.update(canvasEl.width, canvasEl.height)
    particle.draw(ctx)
  })
  
  // 绘制连接线
  drawConnections()
  
  animationId = requestAnimationFrame(animate)
}

// 调整画布大小
const resizeCanvas = () => {
  const canvasEl = canvas.value
  if (!canvasEl) return
  
  canvasEl.width = window.innerWidth
  canvasEl.height = window.innerHeight
  initParticles()
}

onMounted(() => {
  const canvasEl = canvas.value
  if (!canvasEl) return
  
  ctx = canvasEl.getContext('2d')
  resizeCanvas()
  animate()
  
  window.addEventListener('resize', resizeCanvas)
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  window.removeEventListener('resize', resizeCanvas)
})

// 监听颜色变化
watch(() => props.color, () => {
  particles.forEach(particle => {
    particle.color = props.color
  })
})
</script>

<style scoped>
.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
}
</style>
