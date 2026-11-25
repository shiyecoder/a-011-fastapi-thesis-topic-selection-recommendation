<template>
  <div>
    <!-- 搜索 -->
    <el-card shadow="never">
      <el-form inline class="search-form">
        <el-form-item label="标题/方向"><el-input v-model="q.keyword" clearable @keyup.enter="load" /></el-form-item>
        <el-form-item label="类别">
          <el-select v-model="q.categoryId" clearable placeholder="全部">
            <el-option v-for="c in cats" :key="c.id" :label="c.name" :value="c.id"/>
          </el-select>
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="q.difficulty" clearable placeholder="全部">
            <el-option label="易" :value="1"/><el-option label="中" :value="2"/><el-option label="难" :value="3"/>
          </el-select>
        </el-form-item>
        <el-form-item label="状态" v-if="isManager">
          <el-select v-model="q.status" clearable placeholder="全部">
            <el-option label="待审" :value="0"/><el-option label="通过" :value="1"/>
            <el-option label="驳回" :value="2"/><el-option label="撤销" :value="3"/>
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="load">查询</el-button>
          <el-button @click="reset">重置</el-button>
          <el-button v-if="isTeacher" type="success" @click="onAdd">发布选题</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" style="margin-top:14px">
      <el-table :data="list" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60"/>
        <el-table-column prop="title" label="标题" show-overflow-tooltip />
        <el-table-column prop="categoryName" label="类别"/>
        <el-table-column prop="direction" label="方向"/>
        <el-table-column label="难度">
          <template #default="{row}">
            <el-tag :type="['','info','warning','danger'][row.difficulty]||''">{{ ['','易','中','难'][row.difficulty] || '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="teacherName" label="导师"/>
        <el-table-column prop="quota" label="名额"/>
        <el-table-column label="状态">
          <template #default="{row}">
            <el-tag :type="statusTag(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="viewCount" label="浏览"/>
        <el-table-column prop="favoriteCount" label="收藏"/>
        <el-table-column prop="applyCount" label="申请"/>
        <el-table-column label="创建时间">
          <template #default="{row}">{{ $fmt(row.createTime) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{row}">
            <el-button size="small" link type="primary" @click="onView(row)">查看</el-button>
            <el-button v-if="isStudent && row.status===1" size="small" link type="warning" @click="onFav(row)">收藏</el-button>
            <el-button v-if="isStudent && row.status===1" size="small" link type="success" @click="onApply(row)">申请</el-button>
            <el-button v-if="canEdit(row)" size="small" link @click="onEdit(row)">编辑</el-button>
            <el-button v-if="canEdit(row) && row.status===1" size="small" link type="warning" @click="onWithdraw(row)">撤销</el-button>
            <el-button v-if="canEdit(row)" size="small" link type="danger" @click="onDel(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-bar">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize" :total="total"
          :page-sizes="[10,20,50]" layout="total,sizes,prev,pager,next,jumper" @current-change="load" @size-change="load"/>
      </div>
    </el-card>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dlg" :title="form.id ? '编辑选题' : '发布选题'" width="700px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="标题"><el-input v-model="form.title"/></el-form-item>
        <el-form-item label="类别"><el-select v-model="form.category_id" style="width:100%">
          <el-option v-for="c in cats" :key="c.id" :label="c.name" :value="c.id"/>
        </el-select></el-form-item>
        <el-form-item label="方向"><el-input v-model="form.direction"/></el-form-item>
        <el-form-item label="难度">
          <el-radio-group v-model="form.difficulty">
            <el-radio :label="1">易</el-radio><el-radio :label="2">中</el-radio><el-radio :label="3">难</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="名额"><el-input-number v-model="form.quota" :min="1" :max="20"/></el-form-item>
        <el-form-item label="所需技能"><el-input v-model="form.required_skill"/></el-form-item>
        <el-form-item label="关键词">
          <el-select v-model="form.keyword_ids" multiple filterable style="width:100%">
            <el-option v-for="k in kws" :key="k.id" :label="k.word" :value="k.id"/>
          </el-select>
        </el-form-item>
        <el-form-item label="封面图"><ImageUpload v-model="form.cover" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" rows="4"/></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dlg=false">取消</el-button>
        <el-button type="primary" @click="onSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'
import ImageUpload from '@/components/ImageUpload.vue'
import { useUserStore } from '@/store/user'

const router = useRouter()
const userStore = useUserStore()
const roles = computed(() => userStore.user?.roles || [])
const isManager = computed(() => roles.value.includes('admin') || roles.value.includes('teacher'))
const isTeacher = computed(() => roles.value.includes('teacher') || roles.value.includes('admin'))
const isStudent = computed(() => roles.value.includes('student'))

const q = ref({ keyword: '', categoryId: null, difficulty: null, status: null })
const page = ref(1); const pageSize = ref(10); const total = ref(0)
const list = ref([]); const loading = ref(false)
const cats = ref([]); const kws = ref([])
const dlg = ref(false)
const form = ref({})

function statusText (s) { return ['待审核', '已通过', '已驳回', '已撤销'][s] || '-' }
function statusTag (s) { return ['warning', 'success', 'danger', 'info'][s] || '' }
function canEdit (row) {
  return roles.value.includes('admin') ||
    (roles.value.includes('teacher') && row.teacherId === userStore.user.id)
}

async function load () {
  loading.value = true
  try {
    const res = await request.get('/topic/list', { params: { ...q.value, page: page.value, pageSize: pageSize.value } })
    list.value = res.data.list; total.value = res.data.total
  } finally { loading.value = false }
}
function reset () { q.value = { keyword: '', categoryId: null, difficulty: null, status: null }; page.value = 1; load() }

async function loadOpts () {
  cats.value = (await request.get('/category/all')).data
  kws.value = (await request.get('/keyword/all')).data
}

function onAdd () { form.value = { title: '', difficulty: 2, quota: 1, keyword_ids: [] }; dlg.value = true }
function onEdit (row) {
  form.value = { id: row.id, title: row.title, category_id: row.categoryId, direction: row.direction,
    difficulty: row.difficulty, description: row.description, required_skill: row.requiredSkill,
    cover: row.cover, quota: row.quota, keyword_ids: row.keywordIds || [] }
  dlg.value = true
}
async function onSave () {
  if (form.value.id) await request.put(`/topic/${form.value.id}`, form.value)
  else await request.post('/topic', form.value)
  ElMessage.success('保存成功'); dlg.value = false; load()
}
async function onDel (row) {
  await ElMessageBox.confirm(`确定删除选题“${row.title}”？`, '提示', { type: 'warning' })
  await request.delete(`/topic/${row.id}`); ElMessage.success('已删除'); load()
}
async function onWithdraw (row) {
  await ElMessageBox.confirm('确定撤销该选题？', '提示', { type: 'warning' })
  await request.post(`/topic/${row.id}/withdraw`); ElMessage.success('已撤销'); load()
}
async function onFav (row) { await request.post(`/favorite/${row.id}`); ElMessage.success('已收藏') }
async function onApply (row) {
  const { value } = await ElMessageBox.prompt('请填写申请理由', '申请选题', { inputType: 'textarea' })
  await request.post('/application', { topic_id: row.id, reason: value })
  ElMessage.success('申请已提交')
}
function onView (row) { router.push(`/topic/detail/${row.id}`) }

onMounted(() => { loadOpts(); load() })
</script>
