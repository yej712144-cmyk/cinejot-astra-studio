'use strict';
const $=id=>document.getElementById(id);
if(!window.CineJot){$('state').textContent='组件未加载，请完整解压或打开独立 HTML 文件。';document.querySelectorAll('button,input,select').forEach(b=>b.disabled=true)}else{
const {draw,scenes,themes}=window.CineJot;
const formats={'16:9':[1280,720],'9:16':[720,1280],'1:1':[1280,1280],'4:5':[1024,1280],'2.4:1':[1296,540]};
const preset=n=>({aspect:'16:9',id:scenes[n][0],options:{text:scenes[n][2],subtitle:n<5?['T I D A L    S T U D I E S','示意数据','','',scenes[n][3]][n]:scenes[n][3],theme:scenes[n][4]||'tide',fontScale:1,accent:themes[scenes[n][4]]?.[3]||'#ff8964',duration:3,delay:0,value:86}});
const settings=scenes.map((_,n)=>preset(n));
const messages=['字形从海面升起，和太阳使用不同的入场曲线。','数字与刻度同步递增。数值仅供演示。','光标移入、按下，图表随后更新。','圆形遮罩从左侧揭开夜景，文字随背景换色。','圆环按远近分层放大，片名在推进减速后出现。'];
let i=0,t=0,start=0,playing=false,raf=0,loop=false,recording=false,invalid=false;
const total=()=>settings[i].options.duration+settings[i].options.delay;
const stage=$('stage'),past=[],future=[];
function keep(target=i){past.push([target,settings[target],i]);if(past.length>80)past.shift();future.length=0}
function historyStep(from,to){
  if(recording||!from.length)return;
  const [idx,item,show]=from.pop();to.push([idx,settings[idx],i]);settings[idx]=item;choose(show)
}
$('undo').onclick=()=>historyStep(past,future);
$('redo').onclick=()=>historyStep(future,past);
function fit(){
 const el=stage.parentElement,box=el.parentElement;
 const z=Math.min(box.clientWidth/stage.width,box.clientHeight/stage.height);
 el.style.width=Math.round(stage.width*z)+'px';el.style.height=Math.round(stage.height*z)+'px';
}
window.addEventListener('resize',fit);
if(window.ResizeObserver)new ResizeObserver(fit).observe(stage.parentElement.parentElement);
$('safe').onchange=()=>stage.parentElement.classList.toggle('guides',$('safe').checked);
document.querySelectorAll('[data-at]').forEach(el=>el.onclick=()=>{stop();t=total()*Number(el.dataset.at);paint()});
const palette={tide:['潮汐原版','#09222d','#fff5dc','#ff8964','海面与日月'],...themes};
for(const [k,v] of Object.entries(palette)){
  $('theme').add(new Option(v[0],k));$('filter').add(new Option(v[0],k))
}
function filter(){document.querySelectorAll('nav button').forEach((el,n)=>el.hidden=$('filter').value!=='all'&&preset(n).options.theme!==$('filter').value)}
$('filter').onchange=filter;
function resetAt(n){keep();settings[n]=preset(n);choose(n)}

const mediaTypes=['video/mp4;codecs=avc1.42E01F','video/webm;codecs=vp9','video/webm;codecs=vp8','video/mp4','video/webm'];
const mime=window.MediaRecorder && MediaRecorder.isTypeSupported && stage.captureStream && mediaTypes.find(m=>MediaRecorder.isTypeSupported(m));
function refresh(){
  document.querySelectorAll('button,input,select').forEach(el=>{el.disabled=recording});
  for(const id of ['save','still','video'])$(id).disabled=invalid||recording;
  $('undo').disabled=recording||!past.length;$('redo').disabled=recording||!future.length;
  if(!mime){$('video').textContent='录制不可用';$('video').disabled=true}
}
function notify(msg){$('state').classList.toggle('error',invalid||/失败|错误|中断/.test(msg));$('state').textContent=msg}
function advise(o){
 const warnings=[];
 if(Array.from(o.text).length>14||o.subtitle.length>32)warnings.push('长文案，请检查最小画幅的换行与字号。');
 const luminance=c=>[1,3,5].map(j=>parseInt(c.slice(j,j+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((a,n,j)=>a+n*[.2126,.7152,.0722][j],.05);
 const L=luminance(o.accent)/luminance(palette[o.theme][1]);
 if(Math.max(L,1/L)<3)warnings.push('强调色与底色接近，建议提高对比。');
 
 const test=document.createElement('canvas').getContext('2d',{willReadFrequently:true});test.font='28px sans-serif';
 function glyph(ch){test.clearRect(0,0,44,44);test.fillText(ch,3,33);return test.getImageData(0,0,44,44).data.join('')}

 if(/[一-龥]/.test(o.text) && glyph('影')===glyph('像'))warnings.push('中文字体可能缺失，请安装或指定字体后复查。');
 notify(warnings.join(' '))
}
function download(blob,name){
  if(!blob||!blob.size){notify('文件为空，请检查浏览器权限。');return}
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;
  document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
function paint(){
  const c=settings[i],d=formats[c.aspect];
  if(stage.width!==d[0]||stage.height!==d[1]){stage.width=d[0];stage.height=d[1]}
  stage.parentElement.parentElement.classList.toggle('portrait',c.aspect!=='16:9');fit();
  $('dimensions').textContent=d.join(' × ')+' px　/　'+c.aspect;
  draw(stage,c.id,t,c.options);
  $('time').value=t.toFixed(2)+' / '+total().toFixed(2)+' s';
  $('seek').value=1000*t/total();
}
function stop(){playing=false;cancelAnimationFrame(raf);$('play').textContent='播放'}
function tick(now){
  if(!playing)return;
  t=Math.max(0,Math.min(total(),(now-start)/1000));paint();
  if(t>=total()){
    if(loop){start=now;t=0}
    else{stop();return}
  }
  raf=requestAnimationFrame(tick)
}
function run(){
  if(t>=total())t=0;
  playing=true;start=performance.now()-1000*t;$('play').textContent='暂停';raf=requestAnimationFrame(tick)
}
function choose(n){
  if(recording)return;
  stop();i=n;t=0;invalid=false;notify('');refresh();
  const c=settings[i];
  for(const key of ['accent','duration','delay','value'])$(key).value=c.options[key];
  $('aspect').value=c.aspect;$('hex').textContent=c.options.accent.toUpperCase();
  $('title').value=c.options.text;$('valueRow').style.display=['count','donut','curve','columns'].includes(c.id)?'block':'none';
  $('theme').options[0].disabled=i>=5;$('theme').value=c.options.theme;
  $('subtitle').value=c.options.subtitle;$('zoom').value=Math.round(c.options.fontScale*100);
  if($('filter').value!=='all'&&$('filter').value!==preset(i).options.theme){$('filter').value='all';filter()}
  $('count').textContent=String(n+1).padStart(2,'0')+'  /  '+scenes.length;$('name').textContent=scenes[i][1];$('id').textContent=c.id.toUpperCase();
  document.querySelectorAll('nav button').forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)));
  $('hint').textContent=(c.options.theme==='tide'&&messages[i])||palette[c.options.theme][4]+'　/　'+scenes[i][1];advise(c.options);
  if(matchMedia('(prefers-reduced-motion: reduce)').matches){t=total();paint()}
  else{paint();run()}
}
function validate(c){
  if(typeof c.aspect!=='string'||!Object.prototype.hasOwnProperty.call(formats,c.aspect))throw Error('画幅无效');
  const o=c.options;
  if(!o||typeof o.text!=='string'||!o.text.trim()||o.text.length>48)throw Error('请填写 1–48 个字符');
  if(typeof o.theme!=='string'||!Object.prototype.hasOwnProperty.call(palette,o.theme)||(o.theme==='tide'&&scenes.find(s=>s[0]===c.id)[4]))throw Error('未知风格');
  if(!Number.isFinite(o.fontScale)||o.fontScale<.75||o.fontScale>1.25||Math.abs(o.fontScale*20-Math.round(o.fontScale*20))>1e-6)throw Error('请检查字号比例');
  if(typeof o.subtitle!=='string'||o.subtitle.length>60)throw Error('副标题过长');
  if(typeof o.accent!=='string'||!/^#[0-9a-f]{6}$/i.test(o.accent))throw Error('请选择有效的强调色');
  for(const [key,min,max,step] of [['duration',.5,30,10],['delay',0,10,10],['value',0,100,1]]){
    const v=o[key];
    if(!Number.isFinite(v)||v<min||v>max||Math.abs(v*step-Math.round(v*step))>1e-6)
      throw Error('时长 0.5–30 秒，延迟 0–10 秒，保留一位小数。目标值为 0–100 整数。')
  }
}
scenes.forEach((s,n)=>{
  const b=document.createElement('button'),thumb=document.createElement('canvas');
  thumb.width=320;thumb.height=180;thumb.setAttribute('aria-hidden','true');
  draw(thumb,s[0],n===3?1.27:2.3);
  const num=document.createElement('span');num.textContent=String(n+1).padStart(2,'0');
  b.dataset.short=['标题','数字','界面','遮罩','空间'][n];b.setAttribute('aria-label',s[1]);b.append(thumb,num,s[1]);b.onclick=()=>choose(n);document.querySelector('nav').append(b)
});
for(const color of ['#ff8964','#53d6c3','#f1ce6c','#a5b9ff']){
  const swatch=document.createElement('button');
  swatch.style.setProperty('--c',color);swatch.setAttribute('aria-label','强调色 '+color);
  swatch.onclick=()=>{$('accent').value=color;update()};document.querySelector('.color').append(swatch)
}
function update(event){
  if(event?.target===$('theme')){
    $('accent').value=palette[$('theme').value][3];
    $('hint').textContent=$('theme').value==='tide'?messages[i]:palette[$('theme').value][4]+'　/　'+scenes[i][1]
  }
  if(event?.target===$('title')&&i<5&&i!==1&&$('subtitle').value===preset(i).options.subtitle&&$('title').value!==scenes[i][2])$('subtitle').value='';
  const c={id:scenes[i][0],aspect:$('aspect').value,options:{text:$('title').value,theme:$('theme').value,subtitle:$('subtitle').value,fontScale:$('zoom').valueAsNumber/100,accent:$('accent').value,
    duration:$('duration').valueAsNumber,delay:$('delay').valueAsNumber,value:$('value').valueAsNumber}};
  try{validate(c)}catch(e){invalid=true;refresh();notify(e.message);return}
  const u=t/total();keep();settings[i]=c;invalid=false;refresh();
  advise(c.options);
  $('hex').textContent=c.options.accent.toUpperCase();t=total()*u;start=performance.now()-1000*t;paint();
}
document.querySelectorAll('aside input,aside select').forEach(el=>el.oninput=update);
$('play').onclick=()=>playing?stop():run();
$('loop').onclick=()=>{loop=!loop;$('loop').textContent=loop?'循环开':'循环关';$('loop').setAttribute('aria-pressed',String(loop))};
$('seek').oninput=()=>{stop();t=total()*$('seek').value/1000;paint()};
$('reset').onclick=()=>{resetAt(i)};
$('save').onclick=()=>download(new Blob([JSON.stringify(settings[i],null,2)],{type:'application/json'}),'cinejot-'+scenes[i][0]+'.json');
$('load').onclick=()=>$('file').click();
$('file').onchange=async()=>{
  const f=$('file').files[0];if(!f)return;
  try{
    if(f.size>32768)throw Error('文件过大，请选择本动效库保存的参数文件。');
    const raw=JSON.parse(await f.text()),n=scenes.findIndex(s=>s[0]===raw.id);
    if(n<0||!raw.options||typeof raw.options!=='object'||Array.isArray(raw.options))throw Error('未识别的组件参数');
    const c=preset(n);c.aspect=raw.aspect===undefined?'16:9':raw.aspect;
    if(Object.keys(raw.options).some(k=>!Object.prototype.hasOwnProperty.call(c.options,k)))throw Error('包含未知参数，请使用兼容的动效库版本。');
    for(const k of Object.keys(c.options))if(Object.prototype.hasOwnProperty.call(raw.options,k))c.options[k]=raw.options[k];
    if(n<5&&n!==1&&raw.options.subtitle===undefined&&c.options.text!==scenes[n][2])c.options.subtitle='';
    if(raw.options.accent===undefined&&palette[c.options.theme])c.options.accent=palette[c.options.theme][3];
    validate(c);if(recording)return;
    keep(n);
    settings[n]=c;choose(n);notify('已导入 '+f.name)
  }catch(e){notify('导入失败。'+(e instanceof SyntaxError?'请检查 JSON 格式。':e.message))}
  finally{$('file').value=''}
};
$('still').onclick=()=>{stop();const name=settings[i].id+'-'+t.toFixed(2)+'s.png';try{
  const raw=atob(stage.toDataURL('image/png').split(',')[1]);
  download(new Blob([Uint8Array.from(raw,c=>c.charCodeAt(0))],{type:'image/png'}),name)
 }catch(e){notify('保存失败，请允许本地文件下载。')}};
$('video').onclick=()=>{
  const link=$('recordSave');
  if(link.href)URL.revokeObjectURL(link.href);
  link.hidden=true;
  stop();t=0;paint();recording=true;refresh();
  let stream,rec,job,aborted=false;
  const frames=[];
  function cleanup(){
    cancelAnimationFrame(job);
    if(stream)stream.getTracks().forEach(track=>track.stop());
    document.removeEventListener('visibilitychange',cancel);
    recording=false;refresh()
  }
  function cancel(){
    if(document.hidden){aborted=true;if(rec&&rec.state!=='inactive')rec.stop()}
  }
  try{
    stream=stage.captureStream(30);
    rec=new MediaRecorder(stream,{mimeType:mime,videoBitsPerSecond:6500000});
    rec.ondataavailable=e=>{if(e.data.size)frames.push(e.data)};
    rec.onerror=()=>{aborted=true;cleanup();notify('录制失败，可保存参数后用脚本导出。')};
    rec.onstop=()=>{
      cleanup();
      if(aborted){notify('录制已中断，请留在当前页面或使用脚本导出。');return}
      const format=rec.mimeType||mime,ext=format.includes('mp4')?'mp4':'webm';
      notify('预览已录制，格式为 '+ext.toUpperCase()+'。');
      const blob=new Blob(frames,{type:format});
      if(!blob.size){notify('文件为空，请使用参数导出。');return}
      link.href=URL.createObjectURL(blob);link.download=settings[i].id+'-preview.'+ext;
      link.textContent='保存录制文件 · '+link.download;link.hidden=false;
    };
    rec.start();const origin=performance.now();
    const step=now=>{
      t=clampTime((now-origin)/1000);paint();
      if(t<total())job=requestAnimationFrame(step);else if(rec.state==='recording')rec.stop()
    };
    document.addEventListener('visibilitychange',cancel);job=requestAnimationFrame(step);
    notify('录制中，请留在此页。')
  }catch(e){cleanup();notify('此浏览器无法录制，可保存参数后用脚本导出。')}
};
function clampTime(x){return Math.min(total(),Math.max(0,x))}
window.addEventListener('keydown',e=>{
  if(!recording&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z'&&!['INPUT','TEXTAREA'].includes(e.target.tagName)){e.preventDefault();$(e.shiftKey?'redo':'undo').click();return}
  if(!recording&&e.code==='Space'&&e.target===document.body){
    e.preventDefault();$('play').click()
  }
});
function route(){choose(Math.max(0,scenes.findIndex(s=>s[0]===location.hash.slice(1))))}
window.addEventListener('hashchange',route);route();

}
