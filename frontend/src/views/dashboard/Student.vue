<template>
  <div class="stu-dash">
    <!-- 顶部欢迎横幅 -->
    <div class="hero">
      <div class="hero-left">
        <div class="hero-greeting">{{ greeting }}，{{ userStore.user?.realName || userStore.user?.username }} 👋</div>
        <div class="hero-sub">愿你早日选到心仪的毕业论文题目，开启精彩的科研之旅。</div>
        <div class="hero-tags">
          <el-tag v-for="t in interestTags" :key="t" class="hero-tag" round>{{ t }}</el-tag>
          <el-tag v-if="!interestTags.length" class="hero-tag" round type="info">暂未生成兴趣标签</el-tag>
        </div>
      </div>
      <div class="hero-right">
        <el-button type="primary" size="large" @click="$router.push('/recommend')">
          <el-icon><MagicStick/></el-icon>&nbsp;查看智能推荐
        </el-button>
        <el-button size="large" @click="$router.push('/topic/list')">
          <el-icon><Document/></el-icon>&nbsp;浏览全部选题
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="14" class="stat-row">
      <el-col :span="6" v-for="c in data.cards" :key="c.label">
        <div class="dash-card">
          <div class="icon-wrap" :style="{ background: c.color }"><el-icon><component :is="c.icon"/></el-icon></div>
          <div>
            <div class="label">{{ c.label }}</div>
            <div class="value">{{ c.value }}</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="14" class="main-row">
      <!-- 左：推荐选题列表 -->
      <el-col :span="16">
        <div class="panel">
          <div class="panel-header">
            <div class="panel-title"><span class="bar"></span>为你推荐的选题</div>
            <el-button link type="primary" @click="$router.push('/recommend')">更多 →</el-button>
          </div>
          <div v-if="recLoading" class="empty">推荐加载中…</div>
          <div v-else-if="!recList.length" class="empty">暂无推荐，请先完善兴趣标签。</div>
          <div v-else class="rec-list">
            <div class="rec-item" v-for="(it, i) in recList" :key="it.topicId">
              <div class="rec-rank">{{ i + 1 }}</div>
              <div class="rec-body">
                <div class="rec-title" @click="goDetail(it.topicId)">{{ it.title }}</div>
                <div class="rec-meta">
                  <el-tag size="small" type="info" effect="plain">{{ it.categoryName || '未分类' }}</el-tag>
                  <el-tag size="small" effect="plain">{{ it.direction || '—' }}</el-tag>
                  <span class="meta-text"><el-icon><User/></el-icon>{{ it.teacherName || '—' }}</span>
                  <span class="meta-text"><el-icon><Aim/></el-icon>难度 {{ it.difficulty || '—' }}</span>
                  <span class="meta-score">匹配 {{ Math.round((it.score || 0) * 100) }}%</span>
                </div>
                <div class="rec-reason" v-if="it.reason">推荐理由：{{ it.reason }}</div>
              </div>
              <div class="rec-actions">
                <el-button size="small" type="primary" @click="goDetail(it.topicId)">查看</el-button>
              </div>
            </div>
          </div>
        </div>
      </el-col>

      <!-- 右：申请进度 + 快捷入口 + 最近收藏 -->
      <el-col :span="8">
        <div class="panel">
          <div class="panel-header">
            <div class="panel-title"><span class="bar"></span>我的申请进度</div>
            <el-button link type="primary" @click="$router.push('/application/mine')">详情 →</el-button>
          </div>
          <div v-if="!apps.length" class="empty small">尚未提交任何申请</div>
          <el-timeline v-else class="app-timeline">
            <el-timeline-item v-for="a in apps" :key="a.id"
              :type="statusType(a.status)" :hollow="a.status===0" :timestamp="a.createTime" placement="top">
              <div class="tl-title">{{ a.topicTitle }}</div>
              <div class="tl-row">
                <el-tag size="small" :type="statusType(a.status)" effect="light">{{ statusText(a.status) }}</el-tag>
                <span class="tl-teacher">{{ a.topicDirection }}</span>
              </div>
              <div class="tl-reply" v-if="a.reply">导师回复：{{ a.reply }}</div>
            </el-timeline-item>
          </el-timeline>
        </div>

        <div class="panel">
          <div class="panel-header">
            <div class="panel-title"><span class="bar"></span>我的收藏</div>
            <el-button link type="primary" @click="$router.push('/favorite')">查看全部 →</el-button>
          </div>
          <div v-if="!favs.length" class="empty small">收藏夹空空如也</div>
          <ul v-else class="fav-list">
            <li v-for="f in favs" :key="f.id" @click="goDetail(f.topicId)">
              <el-icon class="fav-ico"><Star/></el-icon>
              <span class="fav-title">{{ f.topicTitle }}</span>
              <span class="fav-time">{{ (f.createTime || '').slice(5,10) }}</span>
            </li>
          </ul>
        </div>

        <div class="panel">
          <div class="panel-header"><div class="panel-title"><span class="bar"></span>快捷入口</div></div>
          <div class="quick-grid">
            <div class="quick-item" @click="$router.push('/recommend')">
              <el-icon><MagicStick/></el-icon><span>智能推荐</span>
            </div>
            <div class="quick-item" @click="$router.push('/topic/list')">
              <el-icon><Document/></el-icon><span>选题列表</span>
            </div>
            <div class="quick-item" @click="$router.push('/favorite')">
              <el-icon><Star/></el-icon><span>我的收藏</span>
            </div>
            <div class="quick-item" @click="$router.push('/application/mine')">
              <el-icon><Tickets/></el-icon><span>我的申请</span>
            </div>
            <div class="quick-item" @click="$router.push('/profile/student')">
              <el-icon><User/></el-icon><span>我的画像</span>
            </div>
            <div class="quick-item" @click="$router.push('/profile')">
              <el-icon><Setting/></el-icon><span>个人中心</span>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { MagicStick, Document, Star, Tickets, User, Setting, Aim } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { useUserStore } from '@/store/user'

const props = defineProps({ data: Object })
const userStore = useUserStore()
const router = useRouter()

const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '凌晨好'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const interestTags = computed(() =>
  (props.data?.charts?.cloud || []).slice(0, 8).map(c => c.name).filter(n => n && n !== '暂无')
)

const recList = ref([])
const recLoading = ref(true)
const apps = ref([])
const favs = ref([])

function statusText (s) { return { 0: '待审核', 1: '已通过', 2: '已拒绝' }[s] || '未知' }
function statusType (s) { return { 0: 'warning', 1: 'success', 2: 'danger' }[s] || 'info' }
function goDetail (id) { router.push('/topic/detail/' + id) }

async function loadAll () {
  try {
    const r = await request.get('/recommend', { params: { top: 5 } })
    recList.value = r.data || []
  } finally { recLoading.value = false }
  try {
    const a = await request.get('/application/mine', { params: { page: 1, pageSize: 5 } })
    apps.value = a.data?.list || []
  } catch (e) { /* ignore */ }
  try {
    const f = await request.get('/favorite/list', { params: { page: 1, pageSize: 5 } })
    favs.value = f.data?.list || []
  } catch (e) { /* ignore */ }
}

onMounted(loadAll)
</script>

<style scoped>
.stu-dash { padding-bottom: 16px; }

.hero {
  background: linear-gradient(120deg, #1677ff 0%, #36cfc9 60%, #52c41a 100%);
  color: #fff; border-radius: 12px; padding: 22px 26px;
  display: flex; align-items: center; justify-content: space-between;
  box-shadow: 0 6px 18px rgba(22, 119, 255, .18);
  margin-bottom: 14px; gap: 18px;
}
.hero-left { flex: 1; min-width: 0; }
.hero-greeting { font-size: 22px; font-weight: 600; }
.hero-sub { margin-top: 6px; opacity: .92; font-size: 13px; }
.hero-tags { margin-top: 12px; display: flex; flex-wrap: wrap; gap: 6px; }
.hero-tag {
  background: rgba(255,255,255,.18) !important;
  border-color: rgba(255,255,255,.25) !important;
  color: #fff !important;
}
.hero-right { display: flex; flex-direction: column; gap: 10px; min-width: 200px; }
.hero-right .el-button { justify-content: flex-start; }

.stat-row { margin-bottom: 14px; }

.panel {
  background: #fff; border-radius: 10px;
  box-shadow: 0 1px 3px rgba(0,0,0,.04);
  padding: 14px 18px; margin-bottom: 14px;
}
.panel-header {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 10px;
}
.panel-title { display: flex; align-items: center; font-weight: 600; color: #1f2933; font-size: 15px; }
.bar { width: 4px; height: 16px; background: #1677ff; border-radius: 2px; margin-right: 8px; }
.empty { text-align: center; color: #9aa3b2; padding: 30px 0; font-size: 13px; }
.empty.small { padding: 18px 0; }

.rec-list { display: flex; flex-direction: column; gap: 10px; }
.rec-item {
  display: flex; gap: 14px; align-items: flex-start;
  padding: 12px 14px; border-radius: 8px;
  background: #fafbfd; border: 1px solid #eef1f5;
  transition: all .2s;
}
.rec-item:hover { background: #f0f7ff; border-color: #bfd9ff; transform: translateY(-1px); }
.rec-rank {
  width: 28px; height: 28px; border-radius: 50%; flex-shrink: 0;
  background: #e8eef5; color: #5a6675;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 13px;
}
.rec-item:nth-child(1) .rec-rank { background: #1677ff; color: #fff; }
.rec-item:nth-child(2) .rec-rank { background: #13c2c2; color: #fff; }
.rec-item:nth-child(3) .rec-rank { background: #52c41a; color: #fff; }
.rec-body { flex: 1; min-width: 0; }
.rec-title {
  font-weight: 600; color: #1f2933; font-size: 15px; cursor: pointer;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.rec-title:hover { color: #1677ff; }
.rec-meta {
  margin-top: 6px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
  font-size: 12px; color: #5a6675;
}
.meta-text { display: inline-flex; align-items: center; gap: 4px; }
.meta-score {
  margin-left: auto; padding: 1px 8px; border-radius: 10px;
  background: #e6f4ff; color: #0958d9; font-weight: 600;
}
.rec-reason { margin-top: 6px; font-size: 12px; color: #8c95a3; }
.rec-actions { display: flex; align-items: center; }

.app-timeline { padding-left: 6px; }
.tl-title { font-weight: 600; color: #1f2933; font-size: 14px; }
.tl-row { margin-top: 4px; display: flex; gap: 10px; align-items: center; font-size: 12px; color: #5a6675; }
.tl-teacher { color: #8c95a3; }
.tl-reply { margin-top: 4px; font-size: 12px; color: #5a6675; background: #fafbfd; padding: 6px 8px; border-radius: 4px; }

.fav-list { list-style: none; margin: 0; padding: 0; }
.fav-list li {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 4px; border-bottom: 1px dashed #eef1f5;
  cursor: pointer; font-size: 13px; color: #1f2933;
}
.fav-list li:last-child { border-bottom: none; }
.fav-list li:hover { color: #1677ff; }
.fav-ico { color: #13c2c2; }
.fav-title { flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fav-time { color: #9aa3b2; font-size: 12px; }

.quick-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.quick-item {
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  gap: 6px; padding: 14px 4px; border-radius: 8px;
  background: #fafbfd; cursor: pointer; transition: all .2s;
  font-size: 12px; color: #5a6675;
}
.quick-item .el-icon { font-size: 22px; color: #1677ff; }
.quick-item:hover { background: #e6f4ff; color: #1677ff; transform: translateY(-1px); }
</style>
