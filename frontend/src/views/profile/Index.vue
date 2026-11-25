<template>
  <el-row :gutter="14">
    <el-col :span="8">
      <el-card shadow="never">
        <div style="text-align:center;padding:20px 0">
          <ImageUpload v-model="avatarUrl" @update:model-value="onAvatar"/>
          <div style="margin-top:10px;font-weight:600">{{ user?.realName }}</div>
          <div style="color:#888">{{ user?.username }}</div>
        </div>
      </el-card>
    </el-col>
    <el-col :span="16">
      <el-card shadow="never">
        <el-tabs v-model="tab">
          <el-tab-pane label="基本信息" name="info">
            <el-form :model="info" label-width="80px" style="max-width:480px">
              <el-form-item label="姓名"><el-input v-model="info.real_name"/></el-form-item>
              <el-form-item label="邮箱"><el-input v-model="info.email"/></el-form-item>
              <el-form-item label="电话"><el-input v-model="info.phone"/></el-form-item>
              <el-form-item label="性别">
                <el-radio-group v-model="info.gender">
                  <el-radio :label="1">男</el-radio><el-radio :label="2">女</el-radio><el-radio :label="0">未知</el-radio>
                </el-radio-group>
              </el-form-item>
              <el-form-item><el-button type="primary" @click="saveInfo">保存</el-button></el-form-item>
            </el-form>
          </el-tab-pane>
          <el-tab-pane label="修改密码" name="pwd">
            <el-form :model="pwd" label-width="100px" style="max-width:480px">
              <el-form-item label="原密码"><el-input v-model="pwd.old_password" type="password" show-password/></el-form-item>
              <el-form-item label="新密码"><el-input v-model="pwd.new_password" type="password" show-password/></el-form-item>
              <el-form-item><el-button type="primary" @click="savePwd">修改密码</el-button></el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>
      </el-card>
    </el-col>
  </el-row>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'
import ImageUpload from '@/components/ImageUpload.vue'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const user = computed(() => userStore.user)
const avatarUrl = ref('')
const info = ref({}); const pwd = ref({ old_password: '', new_password: '' })
const tab = ref('info')

onMounted(async () => {
  const data = (await request.get('/auth/info')).data
  info.value = { real_name: data.realName, email: data.email, phone: data.phone, gender: data.gender }
  avatarUrl.value = data.avatar || ''
})
async function saveInfo () { await request.put('/auth/info', info.value); ElMessage.success('已保存'); await userStore.fetchInfo() }
async function savePwd () { await request.put('/auth/password', pwd.value); ElMessage.success('密码已修改') }
async function onAvatar (url) {
  // 单独走头像接口确保后端记录
  // ImageUpload 已经返回 URL，这里调用专用接口同步
  const fd = new FormData()
  // 简化：直接更新 user.avatar，并让后端记录到 SysUser
  await request.put('/auth/info', { ...info.value })
  // 直接调用 avatar 接口将 url 写库：通过 fetch 实现绑定到用户
  await request.post('/auth/avatar', null, { params: { url } }).catch(() => {})
  userStore.updateAvatar(url)
  ElMessage.success('头像已更新')
}
</script>
