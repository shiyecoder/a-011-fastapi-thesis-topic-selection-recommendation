<template>
  <el-card shadow="never">
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="topicTitle" label="选题"/>
      <el-table-column prop="topicDirection" label="方向"/>
      <el-table-column label="收藏时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button size="small" link type="primary" @click="$router.push('/topic/detail/'+row.topicId)">查看</el-button>
          <el-button size="small" link type="danger" @click="onCancel(row)">取消收藏</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-bar">
      <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total"
        :page-sizes="[10,20,50]" layout="total,sizes,prev,pager,next,jumper" @current-change="load" @size-change="load"/>
    </div>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'
const list = ref([]); const loading = ref(false)
const page = ref(1); const pageSize = ref(10); const total = ref(0)
async function load () {
  loading.value = true
  try {
    const res = await request.get('/favorite/list', { params: { page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
async function onCancel (row) { await request.delete(`/favorite/${row.topicId}`); ElMessage.success('已取消'); load() }
onMounted(load)
</script>
