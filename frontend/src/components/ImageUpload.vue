<template>
  <el-upload
    :show-file-list="false"
    :action="uploadUrl"
    :headers="headers"
    accept="image/*"
    :before-upload="beforeUpload"
    :on-success="onSuccess"
    :on-error="onError">
    <div class="uploader-wrap">
      <img v-if="modelValue" :src="modelValue" class="preview" />
      <el-icon v-else class="plus"><Plus/></el-icon>
    </div>
    <template #tip>
      <div class="tip">支持 jpg/png，2M 以内</div>
    </template>
  </el-upload>
</template>

<script setup>
/** 图片上传组件（所有图片字段统一使用） */
import { computed } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({ modelValue: String })
const emit = defineEmits(['update:modelValue'])
const uploadUrl = '/api/upload'
const headers = computed(() => ({ Authorization: `Bearer ${localStorage.getItem('token') || ''}` }))

function beforeUpload (file) {
  if (file.size / 1024 / 1024 > 2) { ElMessage.error('图片不能超过 2M'); return false }
  return true
}
function onSuccess (res) {
  if (res && res.code === 200) {
    emit('update:modelValue', res.data.url)
    ElMessage.success('上传成功')
  } else { ElMessage.error(res?.msg || '上传失败') }
}
function onError () { ElMessage.error('上传失败') }
</script>

<style scoped>
.uploader-wrap {
  width: 120px; height: 120px; border: 1px dashed #d4d7de; border-radius: 6px;
  display: flex; align-items: center; justify-content: center; cursor: pointer;
  background: #fafbfc; transition: border-color .2s;
}
.uploader-wrap:hover { border-color: #1677ff; }
.preview { width: 100%; height: 100%; object-fit: cover; border-radius: 6px; }
.plus { font-size: 28px; color: #b1b5be; }
.tip { font-size: 12px; color: #8c8c8c; margin-top: 4px; }
</style>
