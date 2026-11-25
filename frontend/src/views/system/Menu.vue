<template>
  <el-card shadow="never">
    <div style="margin-bottom:10px">
      <el-button type="success" @click="onAdd(0)">新增顶级菜单</el-button>
    </div>
    <el-table :data="tree" v-loading="loading" row-key="id" default-expand-all stripe>
      <el-table-column prop="menuName" label="菜单名称"/>
      <el-table-column label="类型" width="80">
        <template #default="{row}">
          <el-tag>{{ ['','目录','菜单','按钮'][row.menuType] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="icon" label="图标" width="100"/>
      <el-table-column prop="path" label="路由"/>
      <el-table-column prop="component" label="组件"/>
      <el-table-column prop="perms" label="权限"/>
      <el-table-column prop="sortNo" label="排序" width="80"/>
      <el-table-column label="隐藏" width="80">
        <template #default="{row}">{{ row.hidden ? '是' : '否' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="240">
        <template #default="{row}">
          <el-button size="small" link @click="onAdd(row.id)">新增子项</el-button>
          <el-button size="small" link @click="onEdit(row)">编辑</el-button>
          <el-button size="small" link type="danger" @click="onDel(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dlg" :title="form.id ? '编辑菜单' : '新增菜单'" width="500px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="父菜单ID"><el-input-number v-model="form.parent_id" :min="0"/></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.menu_name"/></el-form-item>
        <el-form-item label="类型">
          <el-radio-group v-model="form.menu_type">
            <el-radio :label="1">目录</el-radio><el-radio :label="2">菜单</el-radio><el-radio :label="3">按钮</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="路由"><el-input v-model="form.path"/></el-form-item>
        <el-form-item label="组件"><el-input v-model="form.component"/></el-form-item>
        <el-form-item label="图标"><el-input v-model="form.icon"/></el-form-item>
        <el-form-item label="权限"><el-input v-model="form.perms"/></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_no" :min="0"/></el-form-item>
        <el-form-item label="是否隐藏">
          <el-switch v-model="form.hidden" :active-value="1" :inactive-value="0"/>
        </el-form-item>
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

const tree = ref([]); const loading = ref(false)
const dlg = ref(false); const form = ref({})

async function load () {
  loading.value = true
  try { tree.value = (await request.get('/system/menu/tree')).data } finally { loading.value = false }
}
function onAdd (pid) { form.value = { parent_id: pid, menu_name: '', menu_type: 2, sort_no: 0, hidden: 0 }; dlg.value = true }
function onEdit (row) {
  form.value = { id: row.id, parent_id: row.parentId, menu_name: row.menuName, menu_type: row.menuType,
    path: row.path, component: row.component, icon: row.icon, perms: row.perms,
    sort_no: row.sortNo, hidden: row.hidden }
  dlg.value = true
}
async function onSave () {
  if (form.value.id) await request.put(`/system/menu/${form.value.id}`, form.value)
  else await request.post('/system/menu', form.value)
  ElMessage.success('已保存'); dlg.value = false; load()
}
async function onDel (row) {
  await ElMessageBox.confirm(`确认删除菜单 ${row.menuName} 及其子项？`, '提示', { type: 'warning' })
  await request.delete(`/system/menu/${row.id}`); ElMessage.success('已删除'); load()
}
onMounted(load)
</script>
