<template>
  <div v-loading="loading">
    <el-row :gutter="14">
      <el-col :span="12">
        <div class="chart-card"><div class="chart-title">选题热度 Top10</div><Chart :option="hotOpt" :height="320"/></div>
      </el-col>
      <el-col :span="12">
        <div class="chart-card"><div class="chart-title">学科方向分布</div><Chart :option="dirOpt" :height="320"/></div>
      </el-col>
    </el-row>
    <el-row :gutter="14" style="margin-top:14px">
      <el-col :span="16">
        <div class="chart-card"><div class="chart-title">每日行为趋势（14天）</div><Chart :option="trendOpt" :height="280"/></div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card"><div class="chart-title">行为漏斗</div><Chart :option="funnelOpt" :height="280"/></div>
      </el-col>
    </el-row>
    <el-row style="margin-top:14px">
      <el-col :span="24">
        <div class="chart-card"><div class="chart-title">关键词云</div><Chart :option="cloudOpt" :height="320"/></div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '@/utils/request'
import Chart from '@/components/Chart.vue'

const loading = ref(false); const data = ref(null)

const hotOpt = computed(() => data.value ? ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['浏览', '收藏', '申请'] },
  grid: { left: 120, right: 10, top: 30, bottom: 20 },
  xAxis: { type: 'value' },
  yAxis: { type: 'category', data: data.value.hotTopics.map(t => t.title) },
  series: [
    { name: '浏览', type: 'bar', data: data.value.hotTopics.map(t => t.view), itemStyle: { color: '#1677ff' } },
    { name: '收藏', type: 'bar', data: data.value.hotTopics.map(t => t.favorite), itemStyle: { color: '#13c2c2' } },
    { name: '申请', type: 'bar', data: data.value.hotTopics.map(t => t.apply), itemStyle: { color: '#52c41a' } }
  ]
}) : {})
const dirOpt = computed(() => data.value ? ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'pie', radius: ['30%', '70%'], data: data.value.directions, label: { formatter: '{b}: {c}' } }],
  color: ['#1677ff', '#13c2c2', '#52c41a', '#36cfc9', '#0958d9', '#73d13d', '#08979c', '#1890ff']
}) : {})
const trendOpt = computed(() => data.value ? ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['浏览', '收藏', '申请'] },
  grid: { left: 30, right: 10, top: 30, bottom: 20 },
  xAxis: { type: 'category', data: data.value.trend.days.map(d => d.slice(5)) },
  yAxis: { type: 'value' },
  series: [
    { name: '浏览', type: 'line', smooth: true, data: data.value.trend.view, itemStyle: { color: '#1677ff' } },
    { name: '收藏', type: 'line', smooth: true, data: data.value.trend.favorite, itemStyle: { color: '#13c2c2' } },
    { name: '申请', type: 'line', smooth: true, data: data.value.trend.apply, itemStyle: { color: '#52c41a' } }
  ]
}) : {})
const funnelOpt = computed(() => data.value ? ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'funnel', sort: 'descending', data: data.value.funnel, label: { formatter: '{b}: {c}' } }],
  color: ['#1677ff', '#13c2c2', '#52c41a']
}) : {})
const cloudOpt = computed(() => data.value ? ({
  tooltip: {},
  series: [{
    type: 'wordCloud', sizeRange: [12, 52], rotationRange: [-30, 30], gridSize: 8,
    textStyle: { color: () => ['#1677ff','#13c2c2','#52c41a','#36cfc9','#0958d9','#73d13d','#08979c','#1890ff'][Math.floor(Math.random()*8)] },
    data: data.value.cloud
  }]
}) : {})

onMounted(async () => {
  loading.value = true
  try { data.value = (await request.get('/behavior/stats')).data } finally { loading.value = false }
})
</script>
