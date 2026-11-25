<template>
  <div>
    <el-row :gutter="14" style="margin-bottom:14px">
      <el-col :span="24">
        <el-card shadow="never">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div><b>智能选题推荐</b>&nbsp;<span style="color:#888">基于你的兴趣与行为，融合 内容相似度 + 协同过滤 算法</span></div>
            <el-button type="primary" @click="load">刷新推荐</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div v-loading="loading">
      <el-empty v-if="!list.length" description="暂无推荐结果"/>
      <el-row :gutter="14">
        <el-col v-for="item in list" :key="item.topicId" :span="8" style="margin-bottom:14px">
          <el-card shadow="hover" class="rc">
            <div class="cover">
              <el-image v-if="item.cover" :src="item.cover" fit="cover" style="width:100%;height:120px"/>
              <div v-else class="ph">无封面</div>
            </div>
            <div class="title">{{ item.title }}</div>
            <div class="meta">
              <el-tag size="small">{{ item.categoryName }}</el-tag>
              <el-tag size="small" type="info">{{ item.direction }}</el-tag>
              <el-tag size="small" :type="['','','warning','danger'][item.difficulty]">
                {{ ['','易','中','难'][item.difficulty] }}
              </el-tag>
              <span style="margin-left:6px;color:#888">导师：{{ item.teacherName }}</span>
            </div>
            <div class="score">推荐分：<b>{{ (item.score*100).toFixed(1) }}</b></div>
            <div class="reason">{{ item.reason }}</div>
            <div style="margin-top:8px">
              <el-button size="small" type="primary" @click="$router.push('/topic/detail/'+item.topicId)">查看详情</el-button>
              <el-button size="small" @click="fav(item)">收藏</el-button>
              <el-button size="small" type="success" @click="apply(item)">申请</el-button>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const list = ref([]); const loading = ref(false)

async function load () {
  loading.value = true
  try { list.value = (await request.get('/recommend', { params: { top: 12 } })).data } finally { loading.value = false }
}
async function fav (item) { await request.post(`/favorite/${item.topicId}`); ElMessage.success('已收藏') }
async function apply (item) {
  const { value } = await ElMessageBox.prompt('请填写申请理由', '申请选题', { inputType: 'textarea' })
  await request.post('/application', { topic_id: item.topicId, reason: value })
  ElMessage.success('申请已提交')
}
onMounted(load)
</script>
<style scoped>
.rc .cover{margin:-20px -20px 12px}
.rc .ph{height:120px;background:#fafbfc;color:#aaa;display:flex;align-items:center;justify-content:center}
.title{font-size:15px;font-weight:600;margin-bottom:8px}
.meta{display:flex;gap:4px;flex-wrap:wrap;font-size:12px;margin-bottom:8px}
.score{color:#1677ff;font-size:13px}
.reason{color:#5a6675;font-size:12px;margin-top:4px;background:#f3f5f9;border-radius:4px;padding:6px 8px;min-height:34px}
</style>
