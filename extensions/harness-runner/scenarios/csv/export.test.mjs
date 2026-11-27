import test from 'node:test'
import assert from 'node:assert/strict'
import {exportCustomers} from './export.mjs'
test('adds UTF-8 BOM and a stable header',()=>assert.equal(exportCustomers([]),'\ufeff客户名称,联系人,备注\r\n'))
test('escapes commas and quotation marks',()=>assert.equal(exportCustomers([{name:'星河,示例',contact:'张"示例',note:'普通'}]),'\ufeff客户名称,联系人,备注\r\n"星河,示例","张""示例",普通'))
test('keeps embedded newlines in a quoted cell',()=>assert.equal(exportCustomers([{name:'青禾',contact:'',note:'第一行\n第二行'}]),'\ufeff客户名称,联系人,备注\r\n青禾,,"第一行\n第二行"'))
test('treats null and missing values as empty',()=>assert.equal(exportCustomers([{name:'A',contact:null}]),'\ufeff客户名称,联系人,备注\r\nA,,'))
test('neutralizes spreadsheet formula prefixes',()=>assert.equal(exportCustomers([{name:'=1+1',contact:'+86',note:'@SUM(A1)'}]),'\ufeff客户名称,联系人,备注\r\n\'=1+1,\'+86,\'@SUM(A1)'))
test('rejects a non-array input',()=>assert.throws(()=>exportCustomers(null)))
