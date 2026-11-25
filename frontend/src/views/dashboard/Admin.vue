<template>
  <div class="dash-page">
    <!-- 卡片 -->
    <el-row :gutter="14">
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

    <!-- 图表 -->
    <el-row :gutter="14" style="margin-top:14px">
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">角色分布</div>
          <Chart :option="roleOpt" :height="220" />
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">选题状态分布</div>
          <Chart :option="statusOpt" :height="220" />
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">行为漏斗</div>
          <Chart :option="funnelOpt" :height="220" />
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="14" style="margin-top:14px">
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">每日新增选题（14天）</div>
          <Chart :option="newTopicOpt" :height="220" />
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">热门关键词 Top10</div>
          <Chart :option="hotKwOpt" :height="220" />
        </div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card">
          <div class="chart-title">近30天活跃用户</div>
          <Chart :option="activeOpt" :height="220" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import Chart from '@/components/Chart.vue'

const props = defineProps({ data: Object })
const c = computed(() => props.data.charts)

const roleOpt = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'pie', radius: ['40%', '70%'], data: c.value.roleDist,
    label: { formatter: '{b}: {c}' } }],
  color: ['#1677ff', '#52c41a', '#13c2c2', '#0958d9']
}))
const statusOpt = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'pie', radius: '70%', data: c.value.topicStatusDist }],
  color: ['#13c2c2', '#52c41a', '#f5222d', '#8c8c8c']
}))
const funnelOpt = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'funnel', sort: 'descending', data: c.value.funnel, label: { formatter: '{b} {c}' } }],
  color: ['#1677ff', '#13c2c2', '#52c41a']
}))
const newTopicOpt = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 30, right: 10, top: 20, bottom: 20 },
  xAxis: { type: 'category', data: c.value.newTopicTrend.days.map(d => d.slice(5)) },
  yAxis: { type: 'value' },
  series: [{ type: 'bar', data: c.value.newTopicTrend.values, itemStyle: { color: '#1677ff' } }]
}))
const hotKwOpt = computed(() => ({
  tooltip: {},
  grid: { left: 80, right: 10, top: 10, bottom: 20 },
  xAxis: { type: 'value' },
  yAxis: { type: 'category', data: c.value.hotKeywords.map(x => x.name).reverse() },
  series: [{ type: 'bar', data: c.value.hotKeywords.map(x => x.value).reverse(), itemStyle: { color: '#13c2c2' } }]
}))
const activeOpt = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 30, right: 10, top: 20, bottom: 20 },
  xAxis: { type: 'category', data: c.value.activeUsers.days.map(d => d.slice(5)) },
  yAxis: { type: 'value' },
  series: [{ type: 'line', smooth: true, areaStyle: {}, data: c.value.activeUsers.values, itemStyle: { color: '#1677ff' } }]
}))
</script>

<style scoped>
.dash-page { height: 100%; }
</style>
