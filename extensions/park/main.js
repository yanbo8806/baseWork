import './style.css'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer.js'
import Viewer from './vendor/smartpark/Viewer/index.js'

const viewer=new Viewer('viewer')
viewer.camera.position.set(30,29,35)
viewer.controls.target.set(0,0,0)
viewer.controls.maxPolarAngle=Math.PI/2.1
viewer.controls.minDistance=12;viewer.controls.maxDistance=75
viewer.scene.add(new THREE.HemisphereLight(0xffffff,0x6d7c88,1.7))
const sun=new THREE.DirectionalLight(0xffffff,2.1);sun.position.set(-12,25,18);sun.castShadow=true
sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-25,right:25,top:25,bottom:-25})
viewer.scene.add(sun)
const loader=new GLTFLoader(),models=new Map(),buildings=[],markers=new Map()
const names=['building-small-a','building-small-b','building-small-c','building-small-d','building-garage','road-straight','road-intersection','grass-trees','grass','pavement','pavement-fountain']
const notify=(message)=>window.parent.postMessage(message,location.origin)
let displayBrand={},separated=false
const text=value=>displayBrand.titles?.[value]||value
function refreshTitles(){
 for(const [id,title] of Object.entries({'scene-title':'园区与工程演示','help':'拖拽旋转 · 滚轮缩放 · 点击设备查看状态','legend-online':'在线设备','legend-alarm':'待处理告警','reset':'园区全景','rotate':viewer.controls.autoRotate?'停止巡览':'自动巡览','floor':separated?'建筑归位':'建筑展开'}))document.getElementById(id).textContent=text(title)
 document.title=(displayBrand.name||'Work工作台')+' · '+text('园区场景')
}

try {
 await Promise.all(names.map(async name=>{const model=await loader.loadAsync(import.meta.env.BASE_URL+'models/'+name+'.glb');models.set(name,model.scene)}))
 function place(name,x,z,rotation=0){
  const model=models.get(name).clone(true)
  const box=new THREE.Box3().setFromObject(model),size=box.getSize(new THREE.Vector3())
  const scale=3.8/Math.max(size.x,size.z);model.scale.setScalar(scale)
  model.position.set(x,-box.min.y*scale,z);model.rotation.y=rotation
  model.traverse(object=>{if(object.isMesh){object.castShadow=true;object.receiveShadow=true}})
  viewer.scene.add(model);return model
 }
 for(let x=-3;x<=3;x++)for(let z=-3;z<=3;z++){
  const px=x*4,pz=z*4
  if(x===0&&z===0)place('road-intersection',px,pz)
  else if(x===0||z===0)place('road-straight',px,pz,z===0?Math.PI/2:0)
  else if(Math.abs(x)===3||Math.abs(z)===3)place('grass-trees',px,pz)
  else if(x===-1&&z===-1)place('pavement-fountain',px,pz)
  else if(x===1&&z===1)place('pavement',px,pz)
  else buildings.push(place(names[(Math.abs(x*3+z))%5],px,pz))
 }
 const base=new THREE.Mesh(new THREE.BoxGeometry(29,0.65,29),new THREE.MeshStandardMaterial({color:0xb6c7b4,roughness:1}))
 base.position.y=-0.4;base.receiveShadow=true;viewer.scene.add(base)
 const anchors=[[-7,5,-6],[7,4,-6],[-7,4,7],[7,3,7],[-9,3,0],[9,4,0],[0,2,11]]
 function update(data){
  const devices=data.devices||[],alarms=data.alarms||[],used=new Set()
  devices.filter((d,i,all)=>all.findIndex(x=>x.productId===d.productId)===i).slice(0,7).forEach((device,index)=>{
   used.add(device.id)
   let marker=markers.get(device.id)
   if(!marker){
    const mesh=new THREE.Mesh(new THREE.SphereGeometry(0.22,12,12),new THREE.MeshStandardMaterial({color:0x22c55e,emissive:0x114522}))
    mesh.position.fromArray(anchors[index]);viewer.scene.add(mesh)
    const label=document.createElement('div');label.className='device-label'
    label.addEventListener('click',()=>notify({type:'work:device',id:device.id}))
    const object=new CSS2DObject(label);object.position.set(0,0.6,0);mesh.add(object)
    marker={mesh,label};markers.set(device.id,marker)
   }
   const alert=alarms.some(a=>a.deviceId===device.id&&!a.processed)
   marker.label.textContent=(device.nickname||device.deviceName).replace('（演示）','')+(alert?' · 告警':'')
   marker.label.classList.toggle('alert',alert)
   marker.mesh.material.color.set(alert?0xf59e0b:device.state===1?0x22c55e:0x94a3b8)
  })
  for(const [id,marker] of markers)if(!used.has(id)){viewer.scene.remove(marker.mesh);marker.label.remove();markers.delete(id)}
 }
 window.addEventListener('message',event=>{
  if(event.origin!==location.origin||event.source!==window.parent)return
  if(event.data?.type==='work:state')update(event.data)
  if(event.data?.type==='work:brand'){
   displayBrand=event.data.brand||{};refreshTitles()
  }
 })
 document.getElementById('rotate').onclick=()=>{viewer.controls.autoRotate=!viewer.controls.autoRotate;refreshTitles()}
 document.getElementById('reset').onclick=()=>{viewer.camera.position.set(30,29,35);viewer.controls.target.set(0,0,0)}
 document.getElementById('floor').onclick=()=>{separated=!separated;buildings.forEach((building,index)=>{building.position.y=separated?index%3*1.5:0});refreshTitles()}
 refreshTitles()
 document.getElementById('loading').remove();notify({type:'work:park-ready'})
 window.addEventListener('beforeunload',()=>viewer.beforeDestroy())
}catch(error){document.getElementById('loading').textContent='园区模型加载失败，请刷新重试';console.error(error)}
