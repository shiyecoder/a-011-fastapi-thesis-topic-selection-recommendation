/** 全局时间格式化工具 */
import dayjs from 'dayjs'

export function formatDateTime (val, fmt = 'YYYY-MM-DD HH:mm:ss') {
  if (!val) return ''
  const d = dayjs(val)
  return d.isValid() ? d.format(fmt) : val
}

export function formatDate (val, fmt = 'YYYY-MM-DD') {
  return formatDateTime(val, fmt)
}
