<template>
  <el-card shadow="never">
    <el-form inline class="search-form">
      <el-form-item label="名称/编码"><el-input v-model="q.keyword" clearable @keyup.enter="load"/></el-form-item>
      <el-form-item>
        <el-button type="primary" @click="load">查询</el-button>
        <el-button type="success" @click="onAdd">新增角色</el-button>
      </el-form-item>
    </el-form>
    <el-table :data="list" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="60"/>
      <el-table-column prop="roleCode" label="角色编码"/>
      <el-table-column prop="roleName" label="角色名称"/>
      <el-table-column prop="remark" label="备注"/>
      <el-table-column label="创建时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
      <el-table-column label="操作" width="260">
        <template #default="{row}">
          <el-button size="small" link @click="onAssign(row)">分配菜单</el-button>
          <el-button size="small" link @click="onEdit(row)">编辑</el-button>
          <el-button size="small" link type="danger" @click="onDel(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-bar">
      <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total"
        layout="total,prev,pager,next" @current-change="load"/>
    </div>

    <el-dialog v-model="dlg" :title="form.id ? '编辑角色' : '新增角色'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="编码"><el-input v-model="form.role_code"/></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.role_name"/></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea"/></el-form-item>
      </el-form>
      <template #footer><el-button @click="dlg=false">取消</el-button><el-button type="primary" @click="onSave">保存</el-button></template>
    </el-dialog>

    <el-dialog v-model="menuDlg" :title="`分配菜单·${currentRole?.roleName || ''}`" width="500px" @closed="onDlgClosed">
      <!-- 按要求：分配菜单中隐藏“菜单管理”选项；v-if 保证每次重新挂载 -->
      <el-tree v-if="menuDlg"
        ref="treeRef" :data="visibleMenuTree"
        :props="{ label: 'menuName', children: 'children' }"
        node-key="id" show-checkbox default-expand-all
        :default-checked-keys="checkedKeys"
        check-strictly/>
      <template #footer><el-button @click="menuDlg=false">取消</el-button><el-button type="primary" @click="onSaveMenu">保存</el-button></template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const q = ref({ keyword: '' })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)
const dlg = ref(false); const form = ref({})
const menuDlg = ref(false); const treeRef = ref()
const menuTree = ref([]); const checkedKeys = ref([]); const currentRole = ref(null)

// 过滤掉菜单管理项（path = /system/menu）
function filterMenu (nodes) {
  return nodes
    .filter(n => n.path !== '/system/menu')
    .map(n => ({ ...n, children: n.children ? filterMenu(n.children) : [] }))
}
const visibleMenuTree = computed(() => filterMenu(menuTree.value))

async function load () {
  loading.value = true
  try {
    const res = await request.get('/system/role/list', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
function onAdd () { form.value = { role_code: '', role_name: '', remark: '', menu_ids: [] }; dlg.value = true }
function onEdit (row) { form.value = { ...row, menu_ids: [] }; dlg.value = true }
async function onSave () {
  // 编辑时保留原有 menu_ids
  if (form.value.id) {
    const existing = (await request.get(`/system/role/${form.value.id}/menus`)).data
    form.value.menu_ids = existing
    await request.put(`/system/role/${form.value.id}`, form.value)
  } else {
    await request.post('/system/role', form.value)
  }
  ElMessage.success('已保存'); dlg.value = false; load()
}
async function onDel (row) {
  await ElMessageBox.confirm(`确认删除角色 ${row.roleName}？`, '提示', { type: 'warning' })
  await request.delete(`/system/role/${row.id}`); ElMessage.success('已删除'); load()
}
async function onAssign (row) {
  currentRole.value = row
  menuTree.value = (await request.get('/system/menu/tree')).data
  checkedKeys.value = (await request.get(`/system/role/${row.id}/menus`)).data || []
  menuDlg.value = true
  // 弹框打开后重置勾选（防止 tree 复用导致状态不同步）
  await nextTick()
  treeRef.value?.setCheckedKeys(checkedKeys.value, false)
}
function onDlgClosed () { checkedKeys.value = []; currentRole.value = null }
async function onSaveMenu () {
  // check-strictly 模式下仅取实际勾选项；另外保留被过滤掉的隐藏项及原本已分配的菜单管理
const checked = treeRef.value.getCheckedKeys()
  // 也保留原本"菜单管理"已被分配的菜单 id（不在 visibleMenuTree 中的）
  const visibleIds = []
  function walk (arr) { for (const n of arr) { visibleIds.push(n.id); if (n.children) walk(n.children) } }
  walk(visibleMenuTree.value)
  const hiddenAlready = checkedKeys.value.filter(k => !visibleIds.includes(k))
  const final = Array.from(new Set([...checked, ...hiddenAlready]))
  await request.put(`/system/role/${currentRole.value.id}`, {
    role_code: currentRole.value.roleCode,
    role_name: currentRole.value.roleName,
    remark: currentRole.value.remark,
    menu_ids: final
  })
  ElMessage.success('分配成功'); menuDlg.value = false
}
onMounted(load)
</script>
