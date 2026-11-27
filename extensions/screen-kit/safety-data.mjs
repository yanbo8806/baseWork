import definitions from './safety-products.json' with { type: 'json' };
import { createGovernmentDemo } from './government-data.mjs';
export { definitions as safetyDefinitions };
export const safetyProducts = Object.entries(definitions.products).map(([product, item]) => ({ product, ...item }));
export const productDefinition = (product) => {
  const spec = definitions.products[product];
  if (!spec) throw new Error('不支持的大屏产品');
  return spec;
};
export const productCollections = (product) => productDefinition(product).collections || definitions.collections;
const points = (labels, values) => values.map((value, i) => ({ label: labels[i], value }));
const days = ['03-10','03-11','03-12','03-13','03-14','03-15','03-16','03-17','03-18'];
const site = (id,name,category,x,y,level=4,status='online',value=null,unit='') => ({id,name,category,x,y,level,status,value,unit});
const event = (id,pointId,name,time,category,level,state,progress,date='2026-03-18') => ({id,pointId,name,occurredAt:date+'T'+time+':00+08:00',category,level,state,progress});
export function createSafetyDemo(product) {
  const spec = productDefinition(product);
  if (product === 'government-v1') return createGovernmentDemo();
  const common = {schema:spec.schema,meta:{title:'',subtitle:'',dataLabel:'独立演示数据 · 非真实监测',updatedAt:'2026-03-18T15:36:12+08:00',location:'示意监测区',weather:'多云 18~26℃ 东南风3级'},metrics:{},charts:{},points:[],devices:[],events:[],resources:[],observations:[],assessments:[]};
  if (product === 'fire-v1') return {
    ...common,
    meta:{...common.meta,title:'咸阳消防安全监测指挥平台',subtitle:'实时监测 · 风险预警 · 快速处置 · 闭环管理',updatedAt:'2026-10-07T14:28:36+08:00',location:'咸阳市',weather:'晴 19~27℃'},
    metrics:{protectedUnits:1286,buildings:3642,sensors:28560,todayAlarms:12,closureRate:100,safetyScore:96.8,safetyDelta:.6,hazardsTotal:186,hazardsOpen:24,hazardsClosed:162,fireTotal:12,responseMinutes:2.6,handlingMinutes:18.4},
    charts:{fireTypes:points(['电气火灾','用火不慎','设备故障','其他'],[40,25,17,18])},
    points:[site('fire-center','秦都区 · 某商业综合体','fire',50,49,1,'alarm'),site('risk-north','北部产业园','risk',64,35,3),site('risk-west','西部物流园','risk',18,43,3),site('risk-south','高新区仓储中心','risk',27,70,3),site('normal-west','学校监测点','normal',24,49),site('normal-north','医疗机构监测点','normal',60,28),site('normal-south','南部交通枢纽','normal',41,74),site('normal-east','东部社区监测点','normal',68,62),site('building-1','重点单位 A','building',33,35),site('building-2','重点单位 B','building',71,18),site('building-3','重点单位 C','building',29,61),site('building-4','重点单位 D','building',36,85)],
    devices:[{id:'smoke',name:'烟感探测器',online:18360,total:18384},{id:'water',name:'消防水压',online:5230,total:5236},{id:'electric',name:'智慧用电',online:3826,total:3830},{id:'video',name:'视频监控',online:1144,total:1148}],
    events:[event('fire-alert-1','fire-center','秦都区 · 某商业综合体','14:21','烟感触发告警',1,'processing',65,'2026-10-07'),event('fire-alert-2','risk-west','西部物流园','13:35','电气温度异常',3,'closed',100,'2026-10-07'),event('fire-alert-3','risk-south','高新区仓储中心','12:16','消防水压偏低',3,'closed',100,'2026-10-07')],
    resources:[{id:'complex',name:'商圈综合体',kind:'commercial',count:286,status:'重点防控'},{id:'schools',name:'学校',kind:'school',count:328,status:'重点防控'},{id:'hospitals',name:'医院',kind:'hospital',count:126,status:'重点防控'},{id:'hubs',name:'交通枢纽',kind:'transport',count:54,status:'重点防控'}]
  };
  return {
    ...common,
    meta:{...common.meta,title:'地质灾害智能监测预警指挥大屏',subtitle:'全域感知 · 实时监测 · 风险研判 · 应急联动'},
    metrics:{hazardSites:268,onlineDevices:1842,todayAlerts:12,areaKm2:86.7,droneFlights:58,onlineRate:99.6,alertsActive:3,eventsProcessing:2,eventsClosed:5,riskIndex:72.6},
    charts:{alertToday:points(['一级预警','二级预警','三级预警','四级预警'],[3,12,28,48]),alertWeek:points(['一级预警','二级预警','三级预警','四级预警'],[7,29,65,102]),alertMonth:points(['一级预警','二级预警','三级预警','四级预警'],[12,58,138,263]),riskTrend:points(['00:00','04:00','08:00','12:00','16:00','20:00','24:00'],[24,34,47,46,58,64,72.6]),
      displacement1:points(days,[0,-2,3,5,8,12,19,24,26.8]),displacement2:points(days,[0,4,10,14,21,25,31,39,42.6]),displacement3:points(days,[0,-4,-3,-2,0,2,5,9,12.3]),
      tilt1:points(days,[.31,.32,.39,.44,.48,.56,.67,.77,.86]),tilt2:points(days,[.27,.34,.42,.46,.61,.68,.79,.82,.97]),tilt3:points(days,[.21,.25,.24,.32,.39,.41,.43,.49,.56]),
      crack1:points(days,[2,3,4.2,5.6,6.8,7.4,8.9,10.1,12.4]),crack2:points(days,[1,2.4,4,5.4,7.3,8,9.2,11.1,13.2]),crack3:points(days,[1,1.5,2,3.4,4.5,5.1,6.3,7.8,8.9]),
      rainfall:points(days.slice(2),[6,12,14,31,56.8,22,9]),waterLevel:points(days.slice(2),[-16.4,-16.9,-16.8,-16,-15.5,-14.8,-14.2])},
    points:[site('monitor-1','1#监测点','normal',50,32,3,'online',26.8,'mm'),site('monitor-2','2#监测点','normal',69,57,2,'online',42.6,'mm'),site('monitor-3','3#监测点','normal',29,56,3,'online',12.3,'mm'),site('monitor-4','北侧边坡K3','risk',39,51,2,'alarm',-.86,'°'),site('monitor-5','西侧边坡K1','normal',25,66,4),site('monitor-6','东侧排土场','normal',49,69,3),site('video-k3','K3边坡视频点位','video',19,26,4),site('slip-zone','滑坡体','risk',42,40,2,'alarm'),site('high-risk','高风险区','risk',64,43,2,'alarm')],
    devices:[{id:'gnss',name:'GNSS站',online:162,total:162},{id:'crack',name:'裂缝计',online:286,total:287},{id:'inclination',name:'倾角仪',online:238,total:238},{id:'rain',name:'雨量站',online:76,total:76},{id:'water',name:'水位计',online:54,total:54},{id:'pressure',name:'孔压计',online:48,total:48},{id:'camera',name:'视频监控',online:96,total:97}],
    events:[event('geo-event-1','monitor-4','北侧边坡K3','15:21','位移异常',2,'processing',65),event('geo-event-2','slip-zone','滑坡体中部','14:08','裂缝加速',3,'review',40),event('geo-event-3','monitor-6','东侧排土场','11:36','地下水位上升',3,'processing',80),event('geo-event-4','monitor-2','南侧边坡K7','09:27','倾角突变',2,'closed',100),event('geo-event-5','monitor-5','西侧边坡K1','08:14','雨量超阈',4,'closed',100)],
    resources:[{id:'uav',name:'无人机巡检',kind:'drone',count:58,status:'今日巡检'},{id:'rescue',name:'应急队伍',kind:'team',count:6,status:'待命'},{id:'shelters',name:'安置点',kind:'shelter',count:3,status:'可用'}],
    observations:[{id:'obs-gnss',pointId:'monitor-1',name:'GNSS位移',current:-18.6,unit:'mm',threshold:30,comparison:'±',delta:-2.8,level:0},{id:'obs-crack',pointId:'slip-zone',name:'裂缝位移',current:12.4,unit:'mm',threshold:15,comparison:'≥',delta:3.1,level:3},{id:'obs-tilt',pointId:'monitor-4',name:'倾角变化',current:.86,unit:'°',threshold:1.5,comparison:'≥',delta:.24,level:2},{id:'obs-rain',pointId:'',name:'雨量(24h)',current:56.8,unit:'mm',threshold:80,comparison:'≥',delta:-12.6,level:0},{id:'obs-water',pointId:'monitor-6',name:'地下水位',current:-14.2,unit:'m',threshold:-12,comparison:'≥',delta:.9,level:3},{id:'obs-pressure',pointId:'monitor-2',name:'孔隙水压力',current:328,unit:'kPa',threshold:400,comparison:'≥',delta:18,level:0}],
    assessments:[{id:'zoning',label:'风险分区识别',result:'已更新',level:0},{id:'anomalies',label:'异常点自动定位',result:'发现 3 处',level:3},{id:'short-risk',label:'短临预警分析',result:'未来6小时：二级',level:2},{id:'report',label:'巡检报告生成',result:'今日已生成 1 份',level:0}]
  };
}
export function createEmptySafetyData(product) {
  const value=createSafetyDemo(product),spec=productDefinition(product);
  for(const metric of spec.metrics)value.metrics[metric.key]=null;
  for(const chart of spec.charts)value.charts[chart.key]=[];
  for(const collection of productCollections(product))value[collection.key]=[];
  value.meta={...value.meta,title:spec.name+'指挥平台',dataLabel:'客户独立数据 · 待录入',updatedAt:new Date().toISOString(),location:'监测区域',weather:'气象数据未接入'};
  return value;
}
function object(value,keys,label){if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).some(key=>!keys.includes(key))||keys.some(key=>!Object.hasOwn(value,key)))throw new Error(label+'字段不完整或包含未知字段');}
function scalar(value,spec){
  if(value===null&&spec.nullable)return;
  if(spec.type==='number'){if(typeof value!=='number'||!Number.isFinite(value)||value<spec.min||value>spec.max||(spec.integer&&!Number.isInteger(value)))throw new Error(spec.label+'数值无效');return;}
  if(typeof value!=='string'||(!spec.allowEmpty&&!value.trim())||value.length>(spec.maxLength||120))throw new Error(spec.label+'文本无效');
  if(spec.options&&!spec.options.includes(value))throw new Error(spec.label+'选项无效');
  if(spec.pattern&&!new RegExp(spec.pattern).test(value))throw new Error(spec.label+'格式无效');
  if(spec.format==='date-time'&&(!/^\d{4}-\d{2}-\d{2}T.+(?:Z|[+-]\d{2}:\d{2})$/.test(value)||!Number.isFinite(Date.parse(value))))throw new Error(spec.label+'必须包含日期和时区');
}
export function validateSafetyData(input,product){
  const spec=productDefinition(product),collections=productCollections(product),fields=['schema','meta','metrics','charts',...collections.map(c=>c.key)];
  object(input,fields,'大屏数据');if(input.schema!==spec.schema)throw new Error('数据版本与产品不匹配');
  const meta=['title','subtitle','dataLabel','updatedAt','location','weather'];object(input.meta,meta,'元信息');
  for(const key of meta)scalar(input.meta[key],{key,label:key,type:'text',maxLength:key==='updatedAt'?50:120,format:key==='updatedAt'?'date-time':undefined});
  object(input.metrics,spec.metrics.map(m=>m.key),'指标');for(const m of spec.metrics)scalar(input.metrics[m.key],m);
  object(input.charts,spec.charts.map(c=>c.key),'图表');for(const c of spec.charts){const rows=input.charts[c.key];if(!Array.isArray(rows)||rows.length>c.maxRows)throw new Error(c.label+'条数无效');for(const row of rows){object(row,['label','value'],'图表点');scalar(row.label,{type:'text',label:'图表标签',maxLength:120});scalar(row.value,{...c,type:'number',nullable:true});}}
  for(const c of collections){const rows=input[c.key];if(!Array.isArray(rows)||rows.length>c.maxRows)throw new Error(c.label+'条数无效');const ids=new Set();for(const row of rows){object(row,c.fields.map(f=>f.key),c.label);for(const f of c.fields)scalar(row[f.key],f);if(ids.has(row.id))throw new Error(c.label+'编号重复');ids.add(row.id);if(c.key==='devices'&&row.online>row.total)throw new Error('在线设备数不能超过总数');if(c.key==='events'&&((row.state==='closed')!==(row.progress===100)))throw new Error('已闭环事件进度须为100%，其他状态须小于100%');}}
  const ids=new Set((input.points||[]).map(p=>p.id));for(const row of [...(input.events||[]),...(input.observations||[])])if(row.pointId&&!ids.has(row.pointId))throw new Error('关联的监测点编号不存在');
  if(new TextEncoder().encode(JSON.stringify(input)).length>262144)throw new Error('大屏数据最大256KB');
  return JSON.parse(JSON.stringify(input));
}
export const displayNumber=(value,digits=1)=>value==null?'--':new Intl.NumberFormat('en-US',{maximumFractionDigits:digits}).format(value);
export const levelLabel=(value)=>['正常','一级','二级','三级','四级'][value]||'未知';
export const eventState=(value)=>({unhandled:'待处理',review:'核查中',processing:'处置中',closed:'已完成'})[value]||value;
