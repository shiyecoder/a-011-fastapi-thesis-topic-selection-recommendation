<template>
  <el-card shadow="never">
    <el-form inline class="search-form">
      <el-form-item label="标题"><el-input v-model="q.keyword" clearable @keyup.enter="load"/></el-form-item>
      <el-form-item label="状态">
        <el-select v-model="q.status" placeholder="全部">
          <el-option label="待审" :value="0"/><el-option label="通过" :value="1"/><el-option label="驳回" :value="2"/>
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="load">查询</el-button>
      </el-form-item>
    </el-form>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="title" label="标题"/>
      <el-table-column prop="teacherName" label="导师"/>
      <el-table-column prop="categoryName" label="类别"/>
      <el-table-column prop="direction" label="方向"/>
      <el-table-column label="状态">
        <template #default="{row}">
          <el-tag :type="['warning','success','danger'][row.status]">
            {{ ['待审','通过','驳回'][row.status] }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="申请时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{row}">
          <el-button v-if="row.status===0" type="success" size="small" @click="onAudit(row,1)">通过</el-button>
          <el-button v-if="row.status===0" type="danger" size="small" @click="onAudit(row,2)">驳回</el-button>
          <el-button size="small" link @click="$router.push('/topic/detail/'+row.id)">查看</el-button>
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

const q = ref({ keyword: '', status: 0 })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)

async function load () {
  loading.value = true
  try {
    const res = await request.get('/topic/list', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
async function onAudit (row, status) {
  let reason = null
  if (status === 2) {
    const r = await ElMessageBox.prompt('请填写驳回理由', '提示', { inputType: 'textarea' })
    reason = r.value
  }
  await request.post(`/topic/${row.id}/audit`, { status, reject_reason: reason })
  ElMessage.success('已处理'); load()
}
onMounted(load)
</script>
