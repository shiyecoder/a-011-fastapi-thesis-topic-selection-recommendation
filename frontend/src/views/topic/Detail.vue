<template>
  <el-card v-if="data" shadow="never">
    <el-page-header @back="$router.back()" :content="data.title" />
    <el-divider />
    <el-row :gutter="20">
      <el-col :span="8">
        <el-image v-if="data.cover" :src="data.cover" fit="cover" style="width:100%;height:220px;border-radius:6px"/>
        <div v-else style="background:#fafbfc;height:220px;border-radius:6px;display:flex;align-items:center;justify-content:center;color:#aaa">暂无封面</div>
      </el-col>
      <el-col :span="16">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="类别">{{ data.categoryName }}</el-descriptions-item>
          <el-descriptions-item label="方向">{{ data.direction }}</el-descriptions-item>
          <el-descriptions-item label="难度">{{ ['','易','中','难'][data.difficulty] }}</el-descriptions-item>
          <el-descriptions-item label="名额">{{ data.quota }}</el-descriptions-item>
          <el-descriptions-item label="导师">{{ data.teacherName }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag>{{ ['待审核','已通过','已驳回','已撤销'][data.status] }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="所需技能">{{ data.requiredSkill }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ $fmt(data.createTime) }}</el-descriptions-item>
          <el-descriptions-item label="关键词" :span="2">
            <el-tag v-for="k in data.keywordNames" :key="k" style="margin-right:6px">{{ k }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="描述" :span="2">
            <div style="white-space:pre-wrap">{{ data.description }}</div>
          </el-descriptions-item>
        </el-descriptions>
        <div style="margin-top:14px">
          浏览：<b>{{ data.viewCount }}</b> &nbsp;
          收藏：<b>{{ data.favoriteCount }}</b> &nbsp;
          申请：<b>{{ data.applyCount }}</b>
        </div>
        <div style="margin-top:14px" v-if="isStudent && data.status===1">
          <el-button type="warning" @click="onFav">收藏</el-button>
          <el-button type="primary" @click="onApply">申请该选题</el-button>
        </div>
      </el-col>
    </el-row>
  </el-card>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import { useUserStore } from '@/store/user'

const route = useRoute()
const data = ref(null)
const userStore = useUserStore()
const isStudent = computed(() => (userStore.user?.roles || []).includes('student'))

async function load () { data.value = (await request.get(`/topic/${route.params.id}`)).data }
async function onFav () { await request.post(`/favorite/${data.value.id}`); ElMessage.success('已收藏') }
async function onApply () {
  const { value } = await ElMessageBox.prompt('请填写申请理由', '申请', { inputType: 'textarea' })
  await request.post('/application', { topic_id: data.value.id, reason: value }); ElMessage.success('申请已提交'); load()
}
onMounted(load)
</script>
