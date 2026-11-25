<template>
  <div>
    <!-- 基础信息 -->
    <el-card shadow="never">
      <div class="hd">基础信息</div>
      <el-form :model="profile" label-width="90px" inline>
        <el-form-item label="学号"><el-input v-model="profile.studentNo"/></el-form-item>
        <el-form-item label="专业"><el-input v-model="profile.major"/></el-form-item>
        <el-form-item label="年级"><el-input v-model="profile.grade"/></el-form-item>
        <el-form-item label="自我介绍" style="width:100%">
          <el-input v-model="profile.bio" type="textarea" rows="2"/>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveProfile">保存</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 兴趣 -->
    <el-card shadow="never" style="margin-top:14px">
      <div class="hd">兴趣标签</div>
      <el-select v-model="interestIds" multiple filterable style="width:100%">
        <el-option v-for="k in kws" :key="k.id" :label="k.word" :value="k.id"/>
      </el-select>
      <el-button style="margin-top:10px" type="primary" @click="saveInterest">保存兴趣</el-button>
    </el-card>

    <!-- 课程 -->
    <el-card shadow="never" style="margin-top:14px">
      <div class="hd">历史课程 <el-button type="success" size="small" @click="onAddCourse">添加</el-button></div>
      <el-table :data="courseList" stripe>
        <el-table-column prop="courseName" label="课程"/>
        <el-table-column prop="score" label="成绩"/>
        <el-table-column prop="semester" label="学期"/>
        <el-table-column label="创建时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
        <el-table-column label="操作" width="140">
          <template #default="{row}">
            <el-button size="small" link @click="onEditCourse(row)">编辑</el-button>
            <el-button size="small" link type="danger" @click="onDelCourse(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-bar">
        <el-pagination v-model:current-page="cPage" v-model:page-size="cPageSize" :total="cTotal"
          layout="total,prev,pager,next" @current-change="loadCourse" />
      </div>
    </el-card>

    <!-- 文献 -->
    <el-card shadow="never" style="margin-top:14px">
      <div class="hd">已读文献 <el-button type="success" size="small" @click="onAddLit">添加</el-button></div>
      <el-table :data="litList" stripe>
        <el-table-column prop="title" label="标题"/>
        <el-table-column prop="direction" label="方向"/>
        <el-table-column prop="readDate" label="阅读日期"/>
        <el-table-column label="创建时间"><template #default="{row}">{{ $fmt(row.createTime) }}</template></el-table-column>
        <el-table-column label="操作" width="140">
          <template #default="{row}">
            <el-button size="small" link @click="onEditLit(row)">编辑</el-button>
            <el-button size="small" link type="danger" @click="onDelLit(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-bar">
        <el-pagination v-model:current-page="lPage" v-model:page-size="lPageSize" :total="lTotal"
          layout="total,prev,pager,next" @current-change="loadLit" />
      </div>
    </el-card>

    <el-dialog v-model="cDlg" :title="cForm.id ? '编辑课程' : '新增课程'" width="420px">
      <el-form :model="cForm" label-width="80px">
        <el-form-item label="课程"><el-input v-model="cForm.course_name"/></el-form-item>
        <el-form-item label="成绩"><el-input-number v-model="cForm.score" :min="0" :max="100"/></el-form-item>
        <el-form-item label="学期"><el-input v-model="cForm.semester"/></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="cDlg=false">取消</el-button>
        <el-button type="primary" @click="saveCourse">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="lDlg" :title="lForm.id ? '编辑文献' : '新增文献'" width="500px">
      <el-form :model="lForm" label-width="80px">
        <el-form-item label="标题"><el-input v-model="lForm.title"/></el-form-item>
        <el-form-item label="方向"><el-input v-model="lForm.direction"/></el-form-item>
        <el-form-item label="阅读日期"><el-date-picker v-model="lForm.read_date" value-format="YYYY-MM-DD"/></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="lDlg=false">取消</el-button>
        <el-button type="primary" @click="saveLit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/utils/request'

const profile = ref({}); const interestIds = ref([]); const kws = ref([])
const courseList = ref([]); const cPage = ref(1); const cPageSize = ref(10); const cTotal = ref(0)
const litList = ref([]); const lPage = ref(1); const lPageSize = ref(10); const lTotal = ref(0)
const cDlg = ref(false); const cForm = ref({})
const lDlg = ref(false); const lForm = ref({})

async function loadAll () {
  profile.value = (await request.get('/student/profile')).data
  interestIds.value = (await request.get('/student/interest/list')).data.map(x => x.keywordId)
  kws.value = (await request.get('/keyword/all')).data
  loadCourse(); loadLit()
}
async function saveProfile () {
  await request.put('/student/profile', profile.value); ElMessage.success('已保存')
}
async function saveInterest () {
  await request.post('/student/interest', { keyword_ids: interestIds.value }); ElMessage.success('已保存')
}
async function loadCourse () {
  const res = await request.get('/student/course/list', { params: { page: cPage.value, pageSize: cPageSize.value } })
  courseList.value = res.data.list; cTotal.value = res.data.total
}
function onAddCourse () { cForm.value = {}; cDlg.value = true }
function onEditCourse (row) { cForm.value = { id: row.id, course_name: row.courseName, score: row.score, semester: row.semester }; cDlg.value = true }
async function saveCourse () {
  if (cForm.value.id) await request.put(`/student/course/${cForm.value.id}`, cForm.value)
  else await request.post('/student/course', cForm.value)
  ElMessage.success('已保存'); cDlg.value = false; loadCourse()
}
async function onDelCourse (row) {
  await ElMessageBox.confirm('确认删除？', '提示', { type: 'warning' })
  await request.delete(`/student/course/${row.id}`); loadCourse()
}
async function loadLit () {
  const res = await request.get('/student/literature/list', { params: { page: lPage.value, pageSize: lPageSize.value } })
  litList.value = res.data.list; lTotal.value = res.data.total
}
function onAddLit () { lForm.value = {}; lDlg.value = true }
function onEditLit (row) { lForm.value = { id: row.id, title: row.title, direction: row.direction, read_date: row.readDate }; lDlg.value = true }
async function saveLit () {
  if (lForm.value.id) await request.put(`/student/literature/${lForm.value.id}`, lForm.value)
  else await request.post('/student/literature', lForm.value)
  ElMessage.success('已保存'); lDlg.value = false; loadLit()
}
async function onDelLit (row) {
  await ElMessageBox.confirm('确认删除？', '提示', { type: 'warning' })
  await request.delete(`/student/literature/${row.id}`); loadLit()
}
onMounted(loadAll)
</script>
<style scoped>.hd{font-weight:600;margin-bottom:10px;font-size:15px;display:flex;justify-content:space-between;align-items:center}</style>
