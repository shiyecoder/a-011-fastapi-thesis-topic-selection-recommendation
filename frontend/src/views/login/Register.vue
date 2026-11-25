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
          加入平台<br/>开启你的<span class="hl">学术之旅</span>
        </h1>
        <p class="brand-sub">
          注册后即可完善个人画像、浏览选题、收藏喜欢的题目并向导师发起申请。
        </p>
        <ul class="features">
          <li><el-icon><Aim /></el-icon> 一站式选题平台</li>
          <li><el-icon><DataAnalysis /></el-icon> 个性化推荐</li>
          <li><el-icon><ChatLineSquare /></el-icon> 在线导师对接</li>
          <li><el-icon><Lock /></el-icon> 信息加密 · 安全可靠</li>
        </ul>
      </div>

      <div class="form-panel">
        <div class="form-header">
          <div class="tag">SIGN UP</div>
          <h2>注册账号</h2>
          <p>请填写以下信息完成注册（默认注册为学生角色）</p>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" class="login-form">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="用户名（4-20位）" size="large" :prefix-icon="User"/>
          </el-form-item>
          <el-form-item prop="real_name">
            <el-input v-model="form.real_name" placeholder="真实姓名" size="large" :prefix-icon="Avatar"/>
          </el-form-item>
          <el-form-item prop="email">
            <el-input v-model="form.email" placeholder="邮箱" size="large" :prefix-icon="Message"/>
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="form.password" placeholder="密码（≥6位）" size="large" show-password :prefix-icon="Lock"/>
          </el-form-item>
          <el-form-item prop="confirm">
            <el-input v-model="form.confirm" placeholder="确认密码" size="large" show-password :prefix-icon="Lock"/>
          </el-form-item>
          <el-button type="primary" size="large" class="submit-btn" :loading="loading" @click="submit">
            注&nbsp;&nbsp;册
          </el-button>
          <div class="form-foot">
            <span>已有账号？</span>
            <router-link to="/login">立即登录</router-link>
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
import { User, Lock, Avatar, Message, Aim, DataAnalysis, ChatLineSquare, Reading } from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const year = new Date().getFullYear()
const form = reactive({ username: '', real_name: '', email: '', password: '', confirm: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' },
             { min: 4, max: 20, message: '长度 4-20', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  email: [{ required: true, message: '请输入邮箱', trigger: 'blur' },
          { type: 'email', message: '邮箱格式错误', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' },
             { min: 6, message: '密码至少 6 位', trigger: 'blur' }],
  confirm: [{ required: true, validator: (r, v, cb) => v === form.password ? cb() : cb(new Error('两次密码不一致')), trigger: 'blur' }]
}

async function submit () {
  await formRef.value.validate()
  loading.value = true
  try {
    await request.post('/auth/register', form)
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (e) {
    ElMessage.error(e?.response?.data?.msg || '注册失败')
  } finally { loading.value = false }
}
</script>

<style scoped>
@import './auth.css';
</style>
