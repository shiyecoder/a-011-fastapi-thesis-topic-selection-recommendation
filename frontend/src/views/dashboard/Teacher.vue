<template>
  <div>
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

    <el-row :gutter="14" style="margin-top:14px">
      <el-col :span="8">
        <div class="chart-card"><div class="chart-title">我的选题状态</div><Chart :option="statusOpt" :height="220"/></div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card"><div class="chart-title">申请趋势（14天）</div><Chart :option="applyOpt" :height="220"/></div>
      </el-col>
      <el-col :span="8">
        <div class="chart-card"><div class="chart-title">申请来源方向</div><Chart :option="dirOpt" :height="220"/></div>
      </el-col>
    </el-row>
    <el-row :gutter="14" style="margin-top:14px">
      <el-col :span="12">
        <div class="chart-card"><div class="chart-title">我的关键词云</div><Chart :option="cloudOpt" :height="220"/></div>
      </el-col>
      <el-col :span="12">
        <div class="chart-card"><div class="chart-title">浏览 / 收藏 Top</div><Chart :option="hotOpt" :height="220"/></div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import Chart from '@/components/Chart.vue'

const props = defineProps({ data: Object })
const c = computed(() => props.data.charts)

const statusOpt = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'pie', radius: ['40%', '70%'], data: c.value.topicStatusDist }],
  color: ['#13c2c2', '#52c41a', '#f5222d', '#8c8c8c']
}))
const applyOpt = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 30, right: 10, top: 20, bottom: 20 },
  xAxis: { type: 'category', data: c.value.applyTrend.days.map(d => d.slice(5)) },
  yAxis: { type: 'value' },
  series: [{ type: 'line', smooth: true, areaStyle: {}, data: c.value.applyTrend.values, itemStyle: { color: '#1677ff' } }]
}))
const dirOpt = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{ type: 'pie', roseType: 'radius', radius: ['25%', '70%'], data: c.value.directions }],
  color: ['#1677ff', '#52c41a', '#13c2c2', '#36cfc9', '#0958d9', '#73d13d']
}))
const cloudOpt = computed(() => ({
  tooltip: {},
  series: [{
    type: 'wordCloud', sizeRange: [12, 38], rotationRange: [-30, 30],
    gridSize: 8, drawOutOfBound: false,
    textStyle: { color: () => ['#1677ff','#13c2c2','#52c41a','#36cfc9','#0958d9','#73d13d','#08979c','#1890ff'][Math.floor(Math.random()*8)] },
    data: c.value.cloud
  }]
}))
const hotOpt = computed(() => ({
  tooltip: { trigger: 'axis' },
  legend: { data: ['浏览', '收藏'] },
  grid: { left: 100, right: 10, top: 30, bottom: 20 },
  xAxis: { type: 'value' },
  yAxis: { type: 'category', data: c.value.hotTopics.map(x => x.title) },
  series: [
    { name: '浏览', type: 'bar', data: c.value.hotTopics.map(x => x.view), itemStyle: { color: '#1677ff' } },
    { name: '收藏', type: 'bar', data: c.value.hotTopics.map(x => x.favorite), itemStyle: { color: '#13c2c2' } }
  ]
}))
</script>
