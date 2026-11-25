<template>
  <el-card shadow="never">
    <el-form inline class="search-form">
      <el-form-item label="状态">
        <el-select v-model="q.status" clearable placeholder="全部">
          <el-option label="待审" :value="0"/><el-option label="通过" :value="1"/><el-option label="拒绝" :value="2"/>
        </el-select>
      </el-form-item>
      <el-form-item><el-button type="primary" @click="load">查询</el-button></el-form-item>
    </el-form>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="studentName" label="申请人"/>
      <el-table-column prop="topicTitle" label="选题"/>
      <el-table-column prop="reason" label="申请理由" show-overflow-tooltip/>
      <el-table-column label="状态">
        <template #default="{row}">
          <el-tag :type="['warning','success','danger'][row.status]">
            {{ ['待审','通过','拒绝'][row.status] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="reply" label="回复"/>
      <el-table-column label="申请时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button v-if="row.status===0" size="small" type="success" @click="reply(row,1)">通过</el-button>
          <el-button v-if="row.status===0" size="small" type="danger" @click="reply(row,2)">拒绝</el-button>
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
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const q = ref({ status: null })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)

async function load () {
  loading.value = true
  try {
    const res = await request.get('/application/audit', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
async function reply (row, status) {
  const { value } = await ElMessageBox.prompt('请填写回复', status === 1 ? '通过' : '拒绝', { inputType: 'textarea' })
  await request.post(`/application/${row.id}/reply`, { status, reply: value })
  ElMessage.success('已回复'); load()
}
onMounted(load)
</script>
