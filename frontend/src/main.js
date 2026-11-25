import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElIcons from '@element-plus/icons-vue'
import zhCn from 'element-plus/es/locale/lang/zh-cn'

import App from './App.vue'
import router from './router'
import './assets/global.css'
// 全局时间格式化注入
import { formatDateTime, formatDate } from '@/utils/date'

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(ElementPlus, { locale: zhCn })

// 注册所有 element 图标，组件中可直接 <el-icon><User/></el-icon>
for (const [key, comp] of Object.entries(ElIcons)) {
  app.component(key, comp)
}

// 全局属性：模板中 {{ $fmt(time) }} 即可统一格式化
app.config.globalProperties.$fmt = formatDateTime
app.config.globalProperties.$fmtDate = formatDate

app.mount('#app')
