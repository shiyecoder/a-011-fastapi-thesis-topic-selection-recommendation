<template>
  <div v-if="loading" class="loading">加载中...</div>
  <component v-else :is="comp" :data="data" />
</template>

<script setup>
/** 角色化首页：根据后端返回 role 字段加载不同组件 */
import { ref, shallowRef, onMounted } from 'vue'
import request from '@/utils/request'
import AdminDash from './Admin.vue'
import TeacherDash from './Teacher.vue'
import StudentDash from './Student.vue'

const loading = ref(true)
const data = ref(null)
const comp = shallowRef(null)

onMounted(async () => {
  const res = await request.get('/dashboard')
  data.value = res.data
  comp.value = { admin: AdminDash, teacher: TeacherDash, student: StudentDash }[res.data.role] || StudentDash
  loading.value = false
})
</script>

<style scoped>
.loading { text-align: center; padding: 60px; color: #5a6675; }
</style>
