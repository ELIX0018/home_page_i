<template>
  <div class="profile-card">
    <!-- 头像 -->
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
    
    <!-- 用户名 -->
    <h1 class="name">{{ config.name || '用户名' }}</h1>
    
    <!-- 职位/描述 -->
    <p class="title">{{ config.title || '个人描述' }}</p>
    
    <!-- 个人简介 -->
    <p v-if="config.bio" class="bio">{{ config.bio }}</p>
    
    <!-- 社交链接 -->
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
  </div>
</template>

<script setup>
defineProps({
  config: {
    type: Object,
    default: () => ({})
  }
})
</script>

<style scoped>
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

/* 响应式设计 */
@media (max-width: 640px) {
  .profile-card {
    padding: 22px 18px;
    margin: 0 8px;
    max-width: 340px;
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
}
</style>
