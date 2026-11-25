/** 路由：先固定基础路由，按需补菜单 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', component: () => import('@/views/login/Login.vue'), meta: { public: true } },
  { path: '/register', component: () => import('@/views/login/Register.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('@/views/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('@/views/dashboard/Index.vue'), meta: { title: '首页' } },
      { path: 'topic/list', component: () => import('@/views/topic/List.vue'), meta: { title: '选题列表' } },
      { path: 'topic/audit', component: () => import('@/views/topic/Audit.vue'), meta: { title: '选题审核' } },
      { path: 'topic/category', component: () => import('@/views/topic/Category.vue'), meta: { title: '类别管理' } },
      { path: 'topic/keyword', component: () => import('@/views/topic/Keyword.vue'), meta: { title: '关键词管理' } },
      { path: 'profile/student', component: () => import('@/views/profile/Student.vue'), meta: { title: '我的画像' } },
      { path: 'recommend', component: () => import('@/views/recommend/Index.vue'), meta: { title: '智能推荐' } },
      { path: 'favorite', component: () => import('@/views/favorite/Index.vue'), meta: { title: '我的收藏' } },
      { path: 'application/mine', component: () => import('@/views/application/Mine.vue'), meta: { title: '我的申请' } },
      { path: 'application/audit', component: () => import('@/views/application/Audit.vue'), meta: { title: '申请审核' } },
      { path: 'behavior', component: () => import('@/views/behavior/Index.vue'), meta: { title: '行为分析' } },
      { path: 'system/user', component: () => import('@/views/system/User.vue'), meta: { title: '用户管理' } },
      { path: 'system/role', component: () => import('@/views/system/Role.vue'), meta: { title: '角色管理' } },
      { path: 'system/menu', component: () => import('@/views/system/Menu.vue'), meta: { title: '菜单管理' } },
      { path: 'profile', component: () => import('@/views/profile/Index.vue'), meta: { title: '个人中心' } },
      { path: 'topic/detail/:id', component: () => import('@/views/topic/Detail.vue'), meta: { title: '选题详情' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.public) return next()
  if (!token) return next('/login')
  next()
})

export default router
