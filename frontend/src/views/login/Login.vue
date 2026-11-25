<template>
  <div class="auth-page">
    <div class="bg" />
    <div class="overlay" />

    <div class="auth-wrap">
      <div class="brand">
        <div class="logo-row">
          <el-icon :size="32"><Reading /></el-icon>
          <span class="logo-text">毕业论文选题智能推荐系统</span>
        </div>
        <h1 class="brand-title">
          以数据为桥<br/>让<span class="hl">选题</span>更<span class="hl">精准</span>
        </h1>
        <p class="brand-sub">
          基于 内容相似度 + 协同过滤 双引擎，结合行为画像，<br/>
          为不同方向的学生匹配最合适的毕业论文题目。
        </p>
        <ul class="features">
          <li><el-icon><Aim /></el-icon> 智能推荐 · 多维评分</li>
          <li><el-icon><DataAnalysis /></el-icon> 行为可视化 · 选题热度全景</li>
          <li><el-icon><ChatLineSquare /></el-icon> 师生互动 · 在线申请审核</li>
          <li><el-icon><Lock /></el-icon> 多角色权限 · 数据安全可控</li>
        </ul>
      </div>

      <div class="form-panel">
        <div class="form-header">
          <div class="tag">SIGN IN</div>
          <h2>欢迎登录</h2>
          <p>请使用账号密码登录系统</p>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" class="login-form" @keyup.enter="submit">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="请输入用户名" size="large" :prefix-icon="User"/>
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="form.password" placeholder="请输入密码" size="large" show-password :prefix-icon="Lock"/>
          </el-form-item>
          <el-button type="primary" size="large" class="submit-btn" :loading="loading" @click="submit">
            登&nbsp;&nbsp;录
          </el-button>
          <div class="form-foot">
            <span>还没有账号？</span>
            <router-link to="/register">立即注册</router-link>
          </div>
          <div class="hint">
            默认账号：<b>admin</b> / <b>teacher01</b> / <b>student01</b>&nbsp;&nbsp;密码：<b>123456</b>
          </div>
        </el-form>
      </div>
    </div>
    <div class="copyright">© {{ year }} 毕业论文选题智能推荐系统</div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Aim, DataAnalysis, ChatLineSquare, Reading } from '@element-plus/icons-vue'
import { useUserStore } from '@/store/user'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const year = new Date().getFullYear()
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

async function submit () {
  await formRef.value.validate()
  loading.value = true
  try {
    await userStore.login(form)
    ElMessage.success('登录成功')
    router.push('/')
  } catch (e) {
    ElMessage.error(e?.response?.data?.msg || '登录失败')
  } finally { loading.value = false }
}
</script>

<style scoped>
@import './auth.css';
</style>
