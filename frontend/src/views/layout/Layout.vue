<template>
  <el-container class="layout">
    <!-- 侧边栏 -->
    <el-aside :width="collapsed ? '64px' : '220px'" class="aside">
      <div class="logo">
        <el-icon><Reading /></el-icon>
        <span v-show="!collapsed">毕设选题推荐</span>
      </div>
      <el-menu
        :default-active="$route.path"
        :collapse="collapsed"
        background-color="#001529"
        text-color="#c9d1d9"
        active-text-color="#ffffff"
        router
        class="side-menu">
        <template v-for="m in visibleMenus" :key="m.id">
          <el-sub-menu v-if="m.children && m.children.length" :index="String(m.id)">
            <template #title>
              <el-icon><component :is="m.icon || 'Menu'" /></el-icon>
              <span>{{ m.menuName }}</span>
            </template>
            <el-menu-item v-for="c in m.children" :key="c.id" :index="c.path">
              <el-icon><component :is="c.icon || 'Document'" /></el-icon>
              <span>{{ c.menuName }}</span>
            </el-menu-item>
          </el-sub-menu>
          <el-menu-item v-else :index="m.path">
            <el-icon><component :is="m.icon || 'Menu'" /></el-icon>
            <template #title><span>{{ m.menuName }}</span></template>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <!-- 顶栏 -->
      <el-header class="header">
        <div class="left">
          <el-icon class="collapse-btn" @click="collapsed = !collapsed">
            <component :is="collapsed ? 'Expand' : 'Fold'" />
          </el-icon>
          <el-breadcrumb>
            <el-breadcrumb-item>{{ $route.meta.title || '首页' }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="right">
          <el-dropdown @command="onUserCmd">
            <span class="user-info">
              <el-avatar :size="32" :src="avatarUrl">
                <el-icon><User /></el-icon>
              </el-avatar>
              <span class="name">{{ user?.realName || user?.username }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile"><el-icon><User/></el-icon>个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided><el-icon><SwitchButton/></el-icon>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view :key="$route.fullPath" />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const router = useRouter()
const collapsed = ref(false)
const user = computed(() => userStore.user)
const avatarUrl = computed(() => user.value?.avatar || '')
// 单子菜单自动展平：一级菜单如果只有1个子菜单，直接呈现该子菜单
const visibleMenus = computed(() =>
  (userStore.menus || []).map(m => {
    if (m.children && m.children.length === 1) {
      const c = m.children[0]
      return { ...c, icon: c.icon || m.icon }
    }
    return m
  })
)

onMounted(async () => {
  if (!userStore.menus.length) await userStore.fetchMenus()
  try { await userStore.fetchInfo() } catch {}
})

async function onUserCmd (cmd) {
  if (cmd === 'profile') router.push('/profile')
  if (cmd === 'logout') {
    await ElMessageBox.confirm('确定退出当前账号？', '提示', { type: 'warning' })
    userStore.logout(); router.push('/login')
  }
}
</script>

<style scoped>
.layout { height: 100vh; }
.aside { background: #001529; transition: width .2s; overflow: hidden; }
.logo {
  height: 56px; display: flex; align-items: center; gap: 8px;
  color: #fff; padding-left: 18px; font-weight: 600;
  border-bottom: 1px solid #1f2937;
}
.logo .el-icon { font-size: 22px; }
.side-menu { border-right: none; }

.header {
  background: #fff; border-bottom: 1px solid #eef0f3;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 20px;
}
.left { display: flex; align-items: center; gap: 18px; }
.collapse-btn { font-size: 20px; cursor: pointer; color: #4b5563; }
.right { display: flex; align-items: center; }
.user-info { display: flex; align-items: center; gap: 8px; cursor: pointer; }
.user-info .name { color: #1f2933; font-weight: 500; }
</style>
