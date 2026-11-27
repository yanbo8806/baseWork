import test from 'node:test'
import assert from 'node:assert/strict'
import { lineSeries, rainfall, donut, fireDonut, gauge } from '../app/yudao-ui-admin-vue3/src/views/report/safety/charts.mjs'
import { publicDonut } from '../app/yudao-ui-admin-vue3/src/views/report/government/charts.mjs'
import { donutOptions } from '../app/yudao-ui-admin-vue3/src/views/report/telecom/model.mjs'

test('independently edited monitoring series align by label without shifting values', () => {
  const result = lineSeries([
    { name: '1#', rows: [{ label: '11-01', value: 0 }, { label: '11-02', value: 5 }] },
    { name: '2#', rows: [{ label: '11-02', value: 12 }, { label: '11-03', value: null }] },
    { name: '3#', rows: [] }
  ])
  assert.deepEqual(result.xAxis.data, ['11-01', '11-02', '11-03'])
  assert.deepEqual(result.series.map(s => s.data), [[0, 5, null], [null, 12, null], [null, null, null]])
})
test('an empty first series does not hide later series and repeated labels retain order', () => {
  const result = lineSeries([
    { name: '1#', rows: [] },
    { name: '2#', rows: [{ label: '11-01', value: 1 }, { label: '11-01', value: 2 }] },
    { name: '3#', rows: [{ label: '11-01', value: 9 }] }
  ])
  assert.deepEqual(result.xAxis.data, ['11-01', '11-01'])
  assert.deepEqual(result.series.map(s => s.data), [[null, null], [1, 2], [9, null]])
})
test('rain and groundwater use their own dates and retain zero, missing and negative values', () => {
  const result = rainfall([{ label: '01', value: 0 }], [{ label: '02', value: -15 }])
  assert.deepEqual(result.xAxis.data, ['01', '02'])
  assert.deepEqual(result.series[0].data, [0, null])
  assert.deepEqual(result.series[1].data, [null, -15])
  assert.deepEqual(rainfall([], [{ label: '02', value: -15 }]).xAxis.data, ['02'])
})
test('unknown ring and gauge readings are not converted into real zero readings', () => {
  for (const chart of [donut, fireDonut]) {
    const series = chart([{ label: '未知', value: null }, { label: '零', value: 0 }]).series[0]
    assert.deepEqual(series.data.map(({name, value}) => ({name, value})), [{ name: '零', value: 0 }])
    assert.equal(series.stillShowZeroSum, false)
  }
  assert.deepEqual(gauge(null).series[0].data, [])
  assert.deepEqual(gauge(0).series[0].data, [{ value: 0 }])
})
test('all product pie charts suppress invented equal shares when the total is zero', () => {
  const charts = [donut([{ label: 'A', value: 0 }]), fireDonut([{ label: 'A', value: 0 }]), publicDonut([{ categoryLabel: 'A', share: 0 }]), donutOptions({ categories: [{ name: 'A', value: 0 }] })]
  for (const chart of charts) assert.equal(chart.series[0].stillShowZeroSum, false)
})
test('missing pie categories do not shift the colors used by the visible legend', () => {
  const value = donut([{ label: '未知', value: null }, { label: '二级', value: 2 }])
  assert.equal(value.series[0].data[0].itemStyle.color, value.color[1])
  const telecom = donutOptions({ categories: [{ name: '未知', value: null }, { name: '断网', value: 3 }] })
  assert.equal(telecom.series[0].data[0].itemStyle.color, telecom.color[1])
})
