<template>
  <el-card shadow="never">
    <el-form inline class="search-form">
      <el-form-item label="用户名/姓名"><el-input v-model="q.keyword" clearable @keyup.enter="load"/></el-form-item>
      <el-form-item label="角色">
        <el-select v-model="q.roleId" clearable placeholder="全部">
          <el-option v-for="r in roles" :key="r.id" :label="r.roleName" :value="r.id"/>
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="q.status" clearable placeholder="全部">
          <el-option label="启用" :value="1"/><el-option label="禁用" :value="0"/>
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="load">查询</el-button>
        <el-button type="success" @click="onAdd">新增用户</el-button>
      </el-form-item>
    </el-form>

    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="username" label="用户名"/>
      <el-table-column prop="realName" label="姓名"/>
      <el-table-column prop="email" label="邮箱"/>
      <el-table-column prop="phone" label="电话"/>
      <el-table-column label="角色">
        <template #default="{row}">
          <el-tag v-for="n in row.roleNames" :key="n" style="margin-right:4px">{{ n }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态">
        <template #default="{row}">
          <el-tag :type="row.status===1 ? 'success' : 'danger'">{{ row.status===1 ? '启用' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="创建时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="260">
        <template #default="{row}">
          <el-button size="small" link @click="onEdit(row)">编辑</el-button>
          <el-button size="small" link type="warning" @click="onReset(row)">重置密码</el-button>
          <el-button size="small" link type="danger" @click="onDel(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-bar">
      <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total"
        :page-sizes="[10,20,50]" layout="total,sizes,prev,pager,next,jumper" @current-change="load" @size-change="load"/>
    </div>

    <el-dialog v-model="dlg" :title="form.id ? '编辑用户' : '新增用户'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item v-if="!form.id" label="用户名"><el-input v-model="form.username"/></el-form-item>
        <el-form-item v-if="!form.id" label="密码"><el-input v-model="form.password" show-password/></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.real_name"/></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email"/></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone"/></el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="form.gender">
            <el-radio :label="1">男</el-radio><el-radio :label="2">女</el-radio><el-radio :label="0">未知</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :label="1">启用</el-radio><el-radio :label="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role_ids" multiple style="width:100%">
            <el-option v-for="r in roles" :key="r.id" :label="r.roleName" :value="r.id"/>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer><el-button @click="dlg=false">取消</el-button><el-button type="primary" @click="onSave">保存</el-button></template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const q = ref({ keyword: '', roleId: null, status: null })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)
const roles = ref([]); const dlg = ref(false); const form = ref({})

async function load () {
  loading.value = true
  try {
    const res = await request.get('/system/user/list', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
async function loadRoles () { roles.value = (await request.get('/system/role/all')).data }
function onAdd () { form.value = { username: '', password: '123456', gender: 0, status: 1, role_ids: [] }; dlg.value = true }
function onEdit (row) {
  form.value = { id: row.id, real_name: row.realName, email: row.email, phone: row.phone,
    gender: row.gender, status: row.status, role_ids: row.roleIds || [] }
  dlg.value = true
}
async function onSave () {
  if (form.value.id) await request.put(`/system/user/${form.value.id}`, form.value)
  else await request.post('/system/user', form.value)
  ElMessage.success('已保存'); dlg.value = false; load()
}
async function onDel (row) {
  await ElMessageBox.confirm(`确认删除用户 ${row.username}？`, '提示', { type: 'warning' })
  await request.delete(`/system/user/${row.id}`); ElMessage.success('已删除'); load()
}
async function onReset (row) {
  await ElMessageBox.confirm('确认重置密码为 123456？', '提示', { type: 'warning' })
  await request.post(`/system/user/${row.id}/reset`); ElMessage.success('已重置')
}

onMounted(() => { loadRoles(); load() })
</script>
