"""Maintain executable scene templates shared by the UI and seed scripts."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def field(name,title,kind='input',required=True,options=None,**props):
    r={'field':name,'title':title,'type':kind,'$required':required}
    if props:r['props']=props
    if options:r['options']=[{'value':v,'label':l} for v,l in options]
    return r
def schema(name,category,color,description,steps,rules,configs):
    return {'name':name,'category':category,'badge':'WORK / '+category,'color':color,'description':description,'submitLabel':'确认提交','successMessage':'提交成功，我们会按流程跟进。','layout':{'steps':steps,'columns':2},'fieldConfig':configs,'collection':{'limit':0,'closesAt':''},'flow':{'mode':'collect','approvers':[]},'rules':rules}
procurement=schema('采购申请与预算核算','采购协同','#2c6a60','从采购需求到预算核算，一次填写即可完成。总额自动计算，大额申请进入审批，办理记录持续跟踪。',['需求与申请人','数量与费用','交付与说明'],[
 field('subject','采购事项'),field('department','申请部门','select',options=[('operations','运营部'),('technology','技术部'),('sales','销售部')]),field('contact','联系人'),field('phone','联系电话'),
 field('item','采购物品'),field('quantity','采购数量','inputNumber',min=1,max=10000,precision=0),field('unit_price','含税单价（元）','inputNumber',min=0,max=1000000,precision=2),field('subtotal','商品金额（元）','inputNumber',min=0,max=1000000000,precision=2),field('shipping','运输安装费（元）','inputNumber',min=0,max=1000000,precision=2),field('total','申请总额（元）','inputNumber',min=0,max=1000000000,precision=2),
 field('delivery','期望到货日期','datePicker'),field('urgent','是否加急','radio',options=[('no','常规'),('yes','加急')]),field('urgent_reason','加急原因',type='textarea',rows=3),field('details','用途与选型说明',type='textarea',rows=4)],{})
for r in procurement['rules']:procurement['fieldConfig'][r['field']]={'step':0 if r['field'] in ['subject','department','contact','phone'] else 1 if r['field'] in ['item','quantity','unit_price','subtotal','shipping','total'] else 2}
procurement['fieldConfig']['phone']['format']='phone'
procurement['fieldConfig']['subtotal'].update(compute={'operator':'multiply','left':'quantity','right':'unit_price'},help='采购数量 × 含税单价，由系统核算。')
procurement['fieldConfig']['total'].update(compute={'operator':'add','left':'subtotal','right':'shipping'},help='商品金额 + 运输安装费；演示发布后，达到 5000 元进入审批。',wide=True)
procurement['fieldConfig']['urgent_reason'].update(visibleWhen={'enabled':True,'field':'urgent','operator':'eq','value':'yes'},wide=True)
service=schema('设备报修与服务工单','服务运营','#3f6fb1','记录故障、补齐现场信息、预约处理方式。按服务类型显示不同问题，后台使用看板管理待办与办结。',['联系人与设备','故障与处理方式','预约与补充'],[
 field('subject','报修主题'),field('company','所在单位'),field('contact','联系人'),field('phone','联系电话'),field('category','服务类型','select',options=[('equipment','设备故障'),('software','软件问题'),('consulting','使用咨询')]),field('serial','设备序列号'),
 field('urgency','影响程度','radio',options=[('normal','一般问题'),('high','影响使用'),('critical','业务中断')]),field('symptom','故障现象',type='textarea',rows=4),field('checks','已检查项目','checkbox',False,options=[('power','供电'),('network','网络'),('restart','重启'),('none','尚未检查')]),field('onsite','需要上门','radio',options=[('no','远程处理'),('yes','上门处理')]),
 field('address','上门地址'),field('date','期望处理日期','datePicker'),field('email','回访邮箱',required=False),field('note','补充说明',required=False,type='textarea',rows=3)],{})
for i,r in enumerate(service['rules']):service['fieldConfig'][r['field']]={'step':0 if i<6 else 1 if i<10 else 2}
service['fieldConfig']['serial']['visibleWhen']={'enabled':True,'field':'category','operator':'eq','value':'equipment'}
service['fieldConfig']['address']['visibleWhen']={'enabled':True,'field':'onsite','operator':'eq','value':'yes'}
service['fieldConfig']['phone']['format']='phone';service['fieldConfig']['email']['format']='email'
training=schema('企业培训报名与需求调研','活动运营','#80664e','报名与学习需求一起收集。线下学员补充到场安排，线上学员直接提交；报名结果可按班次筛选与统计。',['报名信息','课程与参与方式','需求调研'],[
 field('name','姓名'),field('department','所属部门','select',options=[('production','生产部'),('quality','质量部'),('office','综合办公室')]),field('phone','联系电话'),field('email','邮箱地址'),
 field('course','培训主题','select',options=[('ai','AI 与业务应用'),('quality','质量管理'),('safety','安全生产')]),field('mode','参与方式','radio',options=[('onsite','线下参加'),('online','线上参加')]),field('meal','是否需要工作餐','radio',options=[('yes','需要'),('no','不需要')]),field('session','报名场次','select',options=[('am','周三上午'),('pm','周五下午')]),
 field('level','当前熟悉程度','rate',min=1,max=5),field('focus','最关注的能力','checkbox',options=[('forms','低代码表单'),('agents','智能体搭建'),('process','业务流程'),('data','数据分析')]),field('expectation','希望解决的实际问题',type='textarea',rows=4),field('note','其他需求',required=False,type='textarea',rows=3)],{})
for i,r in enumerate(training['rules']):training['fieldConfig'][r['field']]={'step':0 if i<4 else 1 if i<8 else 2}
training['fieldConfig']['meal']['visibleWhen']={'enabled':True,'field':'mode','operator':'eq','value':'onsite'}
training['fieldConfig']['phone']['format']='phone';training['fieldConfig']['email']['format']='email'
gallery=[{'code':'procurement','icon':'ep:shopping-cart','schema':procurement},{'code':'service','icon':'ep:service','schema':service},{'code':'training','icon':'ep:reading','schema':training}]
path=ROOT/'app/yudao-ui-admin-vue3/src/views/work/forms/gallery.json';path.write_text(json.dumps(gallery,ensure_ascii=False,indent=2),encoding='utf-8')
print('Three advanced templates generated.')
