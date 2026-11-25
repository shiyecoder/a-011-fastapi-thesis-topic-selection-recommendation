<template>
  <el-card shadow="never">
    <el-form inline class="search-form">
      <el-form-item label="名称"><el-input v-model="q.keyword" clearable @keyup.enter="load"/></el-form-item>
      <el-form-item>
        <el-button type="primary" @click="load">查询</el-button>
        <el-button type="success" @click="onAdd">新增类别</el-button>
      </el-form-item>
    </el-form>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="name" label="类别名称"/>
      <el-table-column prop="description" label="描述"/>
      <el-table-column label="创建时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{row}">
          <el-button size="small" link @click="onEdit(row)">编辑</el-button>
          <el-button size="small" link type="danger" @click="onDel(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-bar">
      <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total"
        :page-sizes="[10,20,50]" layout="total,sizes,prev,pager,next,jumper" @current-change="load" @size-change="load"/>
    </div>

    <el-dialog v-model="dlg" :title="form.id ? '编辑类别' : '新增类别'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name"/></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea"/></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dlg=false">取消</el-button>
        <el-button type="primary" @click="onSave">保存</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const q = ref({ keyword: '' })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)
const dlg = ref(false); const form = ref({})

async function load () {
  loading.value = true
  try {
    const res = await request.get('/category/list', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
function onAdd () { form.value = { name: '', description: '' }; dlg.value = true }
function onEdit (row) { form.value = { ...row }; dlg.value = true }
async function onSave () {
  if (form.value.id) await request.put(`/category/${form.value.id}`, form.value)
  else await request.post('/category', form.value)
  ElMessage.success('保存成功'); dlg.value = false; load()
}
async function onDel (row) {
  await ElMessageBox.confirm(`确认删除“${row.name}”？`, '提示', { type: 'warning' })
  await request.delete(`/category/${row.id}`); ElMessage.success('已删除'); load()
}
onMounted(load)
</script>
