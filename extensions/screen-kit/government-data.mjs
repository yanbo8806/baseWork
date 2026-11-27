// Standalone municipal demonstration figures transcribed/estimated from the supplied design.
// District coordinates describe the artistic scene, never administrative GIS coordinates.
export function createGovernmentDemo() {
  const district = (id,name,cases,growth,x,y) => ({id,name,cases,growth,x,y});
  const service = (id,name,icon,value,unit,share,categoryLabel,note='') => ({id,name,icon,value,unit,share,categoryLabel,note});
  const operation = (id,name,group,status,value,unit,metricLabel,change=null) => ({id,name,group,status,value,unit,metricLabel,change});
  const task = (id,name,icon,value,unit,trendLabel,change,status) => ({id,name,icon,value,unit,trendLabel,change,status});
  const summary = (id,name,icon,primaryLabel,primaryValue,primaryUnit,status,secondaryLabel,secondaryValue,secondaryUnit,change=null) => ({id,name,icon,primaryLabel,primaryValue,primaryUnit,status,secondaryLabel,secondaryValue,secondaryUnit,change});
  const landmark = (id,name,category,x,y,value=null,unit='',status='正常') => ({id,name,category,x,y,value,unit,status});
  const points = (labels,values) => values.map((value,i) => ({label:labels[i],value}));
  const dates = ['01-20','01-21','01-22','01-23','01-24','01-25','01-26'];
  return {
    schema:'work.government-screen.v1',
    meta:{title:'数字政府 · 智慧政务 · 智慧城市运行指挥平台',subtitle:'一网统管 · 一网通办 · 一屏统览 · 智能决策',dataLabel:'独立演示数据 · 截图示例与估算 · 非真实政务统计',updatedAt:'2026-01-26T10:30:00+08:00',location:'咸阳市',weather:'晴 8~16℃'},
    metrics:{serviceItems:12856,todayCases:28430,onlineRate:98.6,cityEvents:5327,yearCases:186320,yearGrowth:7.8,livelihoodTotal:1186.2,cityClosureRate:99.5},
    charts:{caseTrend:points(dates,[27600,28900,28800,31400,31200,33800,35600]),hotItems:points(['社保服务','户政办理','公积金服务'],[3842,2916,2406]),trafficTrend:points(dates,[1.18,1.32,1.27,1.22,1.29,1.25,1.32]),waterTrend:points(dates,[99.5,99.6,99.8,99.7,99.6,99.7,99.7]),airTrend:points(dates,[29,31,30,49,40,34,36]),securityTrend:points(dates,[271,266,258,263,244,251,236])},
    districts:[district('changwu','长武县',12832,4.8,29,15),district('xunyi','旬邑县',11260,3.9,55,16),district('binzhou','彬州市',15628,5.6,17,27),district('yongshou','永寿县',9854,3.2,37,28),district('jingyang','泾阳县',19327,5.6,68,31),district('sanyuan','三原县',20438,5.9,87,37),district('qian','乾县',17124,4.6,15,41),district('liquan','礼泉县',18215,4.9,20,52),district('qindu','秦都区',32860,8.4,38,48),district('weicheng','渭城区',28395,7.9,63,49),district('wugong','武功县',13890,4.1,12,64),district('xingping','兴平市',24761,6.5,29,73),district('binhe','滨河新区',12870,5.2,78,71)],
    services:[service('education','教育服务','education',238.4,'万人次',10.8,'教育服务'),service('health','医疗卫生','health',312.7,'万人次',26.3,'医疗卫生'),service('insurance','社会保障','shield',586.1,'万人次',49.4,'社会保障'),service('housing','住房保障','home',48.6,'万户',8.1,'住房保障'),service('hotline','便民热线','headset',12345,'',5.4,'其他服务','覆盖 57.8 万户')],
    operations:[operation('traffic','交通运行','monitor','畅通',1.32,'','拥堵指数'),operation('water','能源保障','monitor','运行稳定',99.7,'%','供水保障'),operation('air','生态环境','monitor','优',36,'','AQI'),operation('security','公共安全','monitor','平稳',236,'件','警情数',-8.1),operation('municipal','市容','governance','正常',99.6,'%','处置率'),operation('city','市政','governance','正常',99.4,'%','处置率'),operation('community','园林','governance','正常',99.3,'%','处置率')],
    governance:[task('inspections','网格巡查','clipboard',2486,'次','同比',12.8,'巡查记录汇总'),task('risks','风险预警','alert',126,'件','环比',-3.1,'已录入重点预警'),task('hazards','隐患整改','bell',35,'项','完成率',100,'本期整改任务'),task('closure','城市管理闭环','check',98.9,'%','较上周',0.6,'本期闭环统计')],
    summaries:[summary('business','营商环境','handshake','综合评价',null,'','优','市场主体',98.7,'万户',6.3),summary('foundation','数字底座','database','',null,'','运行稳定','算力资源利用率',72.6,'%'),summary('video','视频汇聚','video','已汇聚',86.4,'万路','','在线率',99.6,'%'),summary('sharing','数据共享','sync','共享数据',32.6,'亿条','','共享调用',1245,'万次/日'),summary('safety','城市安全','shield','',null,'','总体可控','安全事件同比',-12.4,'%'),summary('public','群众感知','users','满意度',99.2,'%','','诉求响应时效',4.3,'小时',-18.6)],
    landmarks:[landmark('public-service','公共服务','service',34,59,12856,'项'),landmark('education-hub','教育高地','education',70,60,238.4,'万人次'),landmark('ecology','生态公园','ecology',62,73,36,'AQI'),landmark('energy','能源枢纽','energy',91,57,99.7,'%'),landmark('alert-zone','重点预警区域','alert',78,20,126,'件','预警')],
    assessments:[{id:'analysis',label:'AI研判',result:'事件趋势预测、智能分级预警',level:0},{id:'suggest',label:'决策建议',result:'政务服务洞察、资源优化配置',level:0},{id:'simulation',label:'政策解读',result:'政策合规评估、办事指南智能推荐',level:0},{id:'report',label:'自报问题生成',result:'生成式政务知识库、辅助方案编制',level:0}]
  };
}
