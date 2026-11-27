import test from 'node:test'
import assert from 'node:assert/strict'
import {departureTime} from './calculation.mjs'
test('10:00 meeting, 60 min travel, arrive 20 min early',()=>assert.deepEqual(departureTime('10:00',60,20),{dayOffset:0,time:'08:40'}))
test('a departure before midnight belongs to the previous day',()=>assert.deepEqual(departureTime('00:15',40,10),{dayOffset:-1,time:'23:25'}))
test('no travel time or buffer',()=>assert.deepEqual(departureTime('09:30',0,0),{dayOffset:0,time:'09:30'}))
test('rejects invalid clock time',()=>assert.throws(()=>departureTime('25:00',10,10)))
test('rejects negative travel time',()=>assert.throws(()=>departureTime('10:00',-1,10)))
test('rejects fractional or missing time values',()=>assert.throws(()=>departureTime('10:00',10.5,undefined)))
