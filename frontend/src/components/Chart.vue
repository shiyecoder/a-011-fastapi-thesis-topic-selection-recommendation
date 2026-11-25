<template>
  <div ref="el" :style="{ width: '100%', height: height + 'px' }"></div>
</template>

<script setup>
/** ECharts 通用封装：传入 option 即可 */
import { onMounted, onBeforeUnmount, watch, ref } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'

const props = defineProps({
  option: { type: Object, required: true },
  height: { type: Number, default: 280 }
})

const el = ref()
let inst = null

function render () {
  if (!inst) inst = echarts.init(el.value)
  inst.setOption(props.option, true)
}
function resize () { inst && inst.resize() }

onMounted(() => { render(); window.addEventListener('resize', resize) })
onBeforeUnmount(() => { window.removeEventListener('resize', resize); inst && inst.dispose() })
watch(() => props.option, render, { deep: true })
</script>
