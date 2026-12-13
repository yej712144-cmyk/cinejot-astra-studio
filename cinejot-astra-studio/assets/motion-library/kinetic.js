/* CineJot · Tide. Time is local seconds. All drawings are deterministic. */
(function () {
  'use strict';
  const scenes = [
    ['type','标题入场','潮汐','TIDAL STUDIES'],
    ['count','数字与数据','潮位指数','TIDE INDEX'],
    ['interface','界面与光标','观测记录','OBSERVATORY'],
    ['mask','图形遮罩','昼与夜','DAY INTO NIGHT'],
    ['depth','空间推进','深蓝','BELOW THE SURFACE']
  ];
  const tau = 2*Math.PI, clamp = x => Math.max(0, Math.min(1,x));
  const ease = x => (x=clamp(x), x*x*(3-2*x));
  const night='#09222d', ivory='#fff5dc', teal='#67c6bd';
  // Each layout draws in a local 960 × 540 safe composition, recomposed for portrait.
  const themes={
    folio:['影像杂志','#f2ecdf','#172920','#c44925','版式与留白'],
    atelier:['高端产品','#102126','#f4ead5','#e3b97d','微距与材质'],
    grid:['极简科技','#edf2f6','#122438','#255ce5','界面与反馈'],
    atlas:['知识图解','#092938','#f5efd3','#79ddcd','数据与注释'],
    cinema:['电影叙事','#141722','#f5ead0','#f99772','空间与节奏'],
    voice:['中文口播','#182425','#fbfaf2','#f2cc5a','气口与重点']
  };
  const added=[
    ['folio','杂志封面','城市的切面','IMAGE JOURNAL   /   08','folio'],
    ['rule','章节划线','海岸来信','CHAPTER    02','folio'],
    ['credit','人物署名','林岚','摄影指导','folio'],
    ['product','产品光环','序时','O R I E L    /    01','atelier'],
    ['spec','材质标注','拉丝金属','表壳细节','atelier'],
    ['signature','品牌收尾','澄光','C R A F T E D    I N    L I G H T','atelier'],
    ['window','窗口展开','工作空间','项目已就绪','grid'],
    ['pointer','点击反馈','预览剪辑','选择一个镜头','grid'],
    ['sweep','百叶转场','另一个角度','VIEW   02','grid'],
    ['columns','柱形比较','播放次数','示意数据','atlas'],
    ['curve','趋势曲线','观测趋势','示意数据','atlas'],
    ['donut','比例环图','完成进度','示意数据','atlas'],
    ['locator','空间定位','观测点','示意位置','atlas'],
    ['iris','光圈转场','余晖','D U S K','cinema'],
    ['horizon','远山视差','山的另一面','BEYOND   THE   RIDGE','cinema'],
    ['credits','片尾滚动','感谢观看','影像志  PRO','cinema'],
    ['caption','口播字幕','一秒钟是怎么来的','第一章','voice'],
    ['keyword','重点高亮','从声音开始','创作笔记','voice'],
    ['steps','步骤提示','调整画面节奏','剪辑示范','voice']
  ];
  scenes.push(...added);
  function design(c,entry,time,o,levels){
    const [id,,title,sub,theme]=entry, [,,fg,ac]=themes[o.theme||theme||'folio'];
    const bg=themes[o.theme||theme||'folio'][1],accent=o.accent||ac;
    const t=clamp((time-(o.delay||0))/(o.duration||3)),[lo,mid,hi]=levels||[0,0,0];
    const a=ease(t/.36), b=ease((t-.12)/.43), r=ease((t-.24)/.46),v=o.value??86;
    const g=c.getContext('2d'),vertical=c.height>c.width;
    const z=Math.min(c.width/(vertical?630:960),c.height/(vertical?820:540)),w=c.width/z,h=c.height/z;
    const W=vertical?510:794, x=-W/2, H=vertical?325:192;
    g.save();g.setTransform(z,0,0,z,c.width/2,c.height/2);
    function fill(x,y,w,h,color,alpha=1){g.globalAlpha=alpha;g.fillStyle=color;g.fillRect(x,y,w,h);g.globalAlpha=1}
    function path(points,color,line=1,alpha=1,closed=false){
      g.beginPath();points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.globalAlpha=alpha;
      if(closed){g.closePath();g.fillStyle=color;g.fill()}else{g.lineWidth=line;g.strokeStyle=color;g.stroke()}g.globalAlpha=1
    }
    function circle(x,y,r,color,line=0,alpha=1,arc=1){
      g.beginPath();g.arc(x,y,Math.max(.001,r),-Math.PI/2,tau*arc-Math.PI/2);
      g.globalAlpha=alpha;if(line){g.strokeStyle=color;g.lineWidth=line;g.stroke()}else{g.fillStyle=color;g.fill()}g.globalAlpha=1
    }
    function ink(c){
      const q=[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255);
      return q[0]*.25+q[1]*.65+q[2]*.1>.55?'#101d23':'#fffdf7'
    }
    function write(s,X,Y,px,col=fg,max=W,align='center',alpha=1,serif=false,wrap=false){
      if(!s)return;
      g.save();g.translate(X,Y);g.fillStyle=col;g.globalAlpha=alpha;
      const family=serif?'"Songti SC","Noto Serif CJK SC",SimSun,Georgia,serif':'"Avenir Next","PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
      g.font=(serif?'500 ':'600 ')+px+'px '+family;
      const chars=Array.from(s);let lines=[s];
      if(wrap&&g.measureText(s).width>max*1.22&&chars.length>4){
        let k=Math.ceil(chars.length/2);
        if(/[。，！？、：）”]/.test(chars[k]))k++;
        lines=[chars.slice(0,k).join('').trim(),chars.slice(k).join('').trim()]
      }
      const lineCap=lines.length>1?(id==='keyword'?Math.min(.66,91/(px*2.25)):Math.min(.69,122/(px*2.25))):1;
      const scale=Math.min(1,...lines.map(l=>max/Math.max(1,g.measureText(l).width)),lineCap);
      g.scale(scale,scale);g.textBaseline='middle';g.textAlign=align;
      lines.forEach((l,i)=>g.fillText(l,0,(i-(lines.length-1)/2)*px*1.25));g.restore()
    }
    const txt=o.text??title, cap=o.subtitle??sub;
    const name=(X=0,Y=0,size=76,max=W,align='center',serif=true,color=fg)=>write(txt,X,Y+(1-a)*28,size*(o.fontScale??1),color,max,align,a,serif,true);
    const tag=(X=0,Y=88,max=W,align='center',color=fg)=>write(cap,X,Y,18,color,max,align,b);
    const motif=vertical?0:W*.255, my=vertical?-112:0;
    function half(){
      name(vertical?0:x,vertical?155:-23,65,vertical?W:W*.46,vertical?'center':'left');
      tag(vertical?0:x,vertical?227:58,vertical?W:W*.44,vertical?'center':'left')
    }
    function grid(){
      for(let j=-10;j<=10;j++)fill(-w/2,j*48,w,.75,fg,.075);
      for(let j=-20;j<=20;j++)fill(j*48,-h/2,.75,h,fg,.075)
    }
    fill(-w/2,-h/2,w,h,bg);
    if(time<(o.delay||0)){g.restore();return}
    switch(id){
      case 'folio':
        fill(x,-H,W*a,1.5,fg);fill(x,H,W,1,fg,.5);
        for(let j=0;j<8;j++){
          const l=26+j*6,d=ease((t-j*.031)/.6);
          fill(x+j*(W/8),-H+21,W/8-4,(H*.81+l*.6)*d,accent,.28+j*.1);
          fill(x+j*(W/8),-H+21,W/8-4,4,fg);
        }
        name(x,H*.50,84,W,'left');tag(x,H-16,W,'left');break;
      case 'rule':
        fill(x,-104,64,5,accent);fill(x,-78,W*b,1,fg,.6);
        name(x,0,80,W,'left');tag(x,104,W,'left');break;
      case 'credit':
        for(let j=0;j<10;j++)circle(motif,my,12+(j+1)*17,accent,1.2,a*(1-j*.08),ease(t*2-j*.035));
        fill(x,vertical?95:-92,W*.28*a,4,accent);half();break;
      case 'product':case 'spec':
        for(let i=0;i<5;i++){
          let rad=(107+i*14+lo*6)*(.82+.18*a);
          const gr=g.createLinearGradient(motif-rad,my-rad,motif+rad,my+rad);
          gr.addColorStop(0,bg);gr.addColorStop(.32+t*.2,accent);gr.addColorStop(.62,fg);gr.addColorStop(.82,bg);gr.addColorStop(1,accent);
          circle(motif,my,rad,gr,i%2?2:10,a);
        }
        for(let j=0;j<60;j++){
          let q=j*tau/60+t*.29;
          path([97, j%5?91:77].map(rr=>[motif+Math.sin(q)*rr,my-Math.cos(q)*rr]),accent,2,b)
        }
        if(id==='spec'){
          const pts=[[motif-115,my+72],[motif-173,my+129],[motif-230,my+129]];
          path(pts,fg,1.7,b);circle(...pts[0],5,fg,0,b)
        }else{
          for(let q of [t*.4+.83,-.78])path([[motif,my],[motif+Math.sin(q)*72,my-Math.cos(q)*72]],fg,5,b)
        }half();break;
      case 'signature':
        for(let j=-1;j<=1;j++)path([[j*22-18*a,-90],[j*22,-128],[j*22+18*a,-90]],accent,3,a);
        name();tag();fill(-W*.23*r,61,W*.46*r,1,accent);break;
      case 'window':case 'pointer':case 'interface':
        grid();fill(x,-165+30*(1-a),W,330,fg,a);fill(x+2,-163+30*(1-a),W-4,326,bg,a);
        for(let j=0;j<3;j++)circle(x+24+j*17,-132,4,accent,0,a);
        fill(x,-106,W,1,fg,a*.34);name(0,-30,48,W-55,'center',false);
        if(id==='window'){
          tag(0,43,W*.85);fill(x+34,104,(W-68)*b,6,accent)
        }else{
          fill(-104,49,208,55,accent,a);tag(0,77,176,'center',ink(accent));
          const X=149-83*b,Y=159-77*b;
          circle(X,Y,35*r,fg,1.5,b*(1-r));
          path([[X,Y],[X+4,Y+35],[X+15,Y+23],[X+32,Y+20]],fg,0,a,true)
        }break;
      case 'sweep':case 'mask':
        for(let j=0;j<12;j++)fill(-w/2+j*w/12,-h/2,w/12+1,h*ease(t*2-j*.049),accent,.97);
        if(t>.48){name(0,0,64,W,'center',false,ink(accent));tag(0,84,W,'center',ink(accent))}
        break;
      case 'columns':case 'curve':
        grid();name(x,-H+28,40,W,'left',false);tag(x,H-10,W/2,'left');
        write(Math.round(v*b)+'%',W/2,H-16,30,fg,125,'right',a);
        {let pts=[];for(let j=0;j<13;j++){
          const X=x+W*(j+.5)/13;
          const bh=(.19+.04*j+.13*Math.sin(1.7*j))*(H*1.66)*ease((t-.018*j)*2.05)*(.48+v*.0052);
          pts.push([X,H-56-bh]);
          if(id==='columns')fill(X-W/36,H-56-bh,W/18,bh,accent,.45+.045*j)
        }if(id==='curve'){path(pts,accent,4);pts.forEach(([x,y])=>circle(x,y,4,fg))}}
        fill(x,H-56,W,1,fg,.5);break;
      case 'donut':case 'count':
        circle(motif,my,132,fg,24,.14);circle(motif,my,132+lo*4,accent,24,1,b*v/100);
        write(Math.round(v*b)+'%',motif,my,66,fg,205);half();break;
      case 'locator':
        grid();for(let j=0;j<13;j++)circle(motif-48+3*j,my+34-3*j,16+j*12,accent,1,.64*a,1);
        circle(motif,my,8,fg);circle(motif,my,(t*2%1)*80+12,accent,2,1-t*2%1);half();break;
      case 'iris':
        for(let j=0;j<11;j++)circle(0,0,Math.hypot(w,h)*(.56-.033*j)*ease((t+.6-.03*j)),j%2?bg:accent,0,j%2?1:.06+j*.014);
        circle(0,0,Math.min(w,h)*.29*a,bg);name(0,0,59,W*.65);tag(0,70,W*.48);break;
      case 'horizon':case 'type':
        circle(w*.19,h*.03-68*b,64+lo*8,accent);
        for(let j=0;j<4;j++){
          let pts=[[-w/2,h/2]];for(let i=0;i<=100;i++){
            let q=i/100*12+t*(1+j)*.64+j*2;
            pts.push([w*(i/100-.5),.08*h+j*.073*h+30*Math.sin(q)+10*Math.sin(2.25*q)])}
          pts.push([w/2,h/2]);path(pts,fg,0,.12+j*.08,true)
        }
        name(x,-h*.23,64,W,'left');tag(x,-h*.23+72,W*.53,'left');break;
      case 'credits':case 'depth':
        for(let j=0;j<96;j++){let R=((j*.267+t*.155)%1)*w*.76,A=j*2.39;
          circle(R*Math.cos(A),R*Math.sin(A),.4+R*.002+hi,accent,0,.6)}
        name(0,55-96*t,62);tag(0,128-96*t,W*.8);break;
      case 'caption':case 'keyword':case 'steps':
        {let Y=id==='caption'?H*.53:12;
        if(id==='steps'){for(let j=0;j<4;j++)fill(x+j*W/4,-130,W/4-8,7,accent,j<1+3*b?1:.22)}
        if(id==='keyword')fill(x,Y-50,W*b,105,accent);
        else fill(x,Y+59,W*b,4,accent);
        if(id==='keyword'){
          name(0,Y,57,W-28,'center',false,fg);
          g.save();g.beginPath();g.rect(x,Y-50,W*b,105);g.clip();
          name(0,Y,57,W-28,'center',false,ink(accent));g.restore()
        }else name(0,Y,57,W-28,'center',false,fg);
        tag(x,Y-84,W,'left');break}
    }
    if(levels){
      for(let j=0;j<20;j++)circle(x+j*W/19,H+26,1.4+hi*2,accent,0,.23+mid*.6)
    }
    g.restore()
  }

  function draw(canvas,id,seconds,options={},levels=null) {
    const scene=scenes.find(s=>s[0]===id);
    if (!scene) throw Error('Unknown id');
    const {text=scene[2],accent='#ff8964',duration=3,delay=0,value=86}=options;
    if (![seconds,duration,delay,value].every(Number.isFinite) || duration<=0 || delay<0 ||
        value<0 || value>100 || typeof text!=='string' || !text.trim() ||
        !/^#[0-9a-f]{6}$/i.test(accent)) throw Error('Check title, timing, value and color');
    if(options.theme && options.theme!=='tide' && !Object.prototype.hasOwnProperty.call(themes,options.theme))throw Error('Unknown theme');
    if(scene[4]&&options.theme==='tide')throw Error('Tide needs a legacy component');
    if(scene[4] || (options.theme && options.theme!=='tide')){design(canvas,scene,seconds,options,levels);return}
    const g=canvas.getContext('2d'), w=canvas.width, h=canvas.height;
    const u=clamp((seconds-delay)/duration), t=3*u;
    const [bass,mid,high]=levels||[0,0,0];
    const box=Math.min(w/(h>=w?700:960),h/540);
    const W=w/box, H=h/box;
    const circle=(x,y,r,c,stroke=0)=>{
      g.beginPath();g.arc(x,y,Math.max(0,r),0,tau);
      if(stroke){g.strokeStyle=c;g.lineWidth=stroke;g.stroke()}
      else{g.fillStyle=c;g.fill()}
    };
    function rect(x,y,width,height,c){g.fillStyle=c;g.fillRect(x,y,width,height)}
    function label(txt,x,y,size,c,max,serif=false,align='center'){
      if(txt===text)size*=options.fontScale??1;
      g.font=(serif?'500 ':'600 ')+size+'px '+(serif?'"Songti SC","Noto Serif CJK SC",SimSun,serif':'"Avenir Next","PingFang SC","Microsoft YaHei",sans-serif');
      const ratio=Math.min(1,max/Math.max(1,g.measureText(txt).width),.87*W/Math.max(1,g.measureText(txt).width));
      g.save();g.fillStyle=c;g.textAlign=align;g.textBaseline='middle';g.translate(x,y);
      if(txt===text && ratio<.64 && Array.from(text).length>5 && ['type','mask','depth'].includes(id)){
        const letters=Array.from(text),k=Math.ceil(letters.length/2);
        const lines=[letters.slice(0,k).join(''),letters.slice(k).join('')];
        const scale=Math.min((id==='mask'?76:126)/(size*2.3),...lines.map(l=>Math.min(.84*W,max)/g.measureText(l).width));
        g.scale(scale,scale);lines.forEach((l,k)=>g.fillText(l,0,(k-.5)*size*1.12))
      }else{g.scale(ratio,ratio);g.fillText(txt,0,0)}g.restore();
    }
    function sky(){
      const shade=g.createLinearGradient(0,-H*.5,0,78);
      shade.addColorStop(0,'#081a27');shade.addColorStop(1,'#123f4a');
      rect(-W/2,-H/2,W,H,shade);
      for(let j=0;j<66;j++){
        const x=W*((j*.618034)%1-.5);
        const y=-(H/2)*(.075+(j*.3717)%1);
        g.globalAlpha=.32+.16*Math.cos(2*t+j);
        circle(x,y,j%6===0?1.4:.85,ivory);
      }
      g.globalAlpha=1
    }
    function inkOn(color){
      const v=parseInt(color.slice(1),16);
      const light=[v>>16,(v>>8)&255,v&255].map(n=>Math.pow(n/255,2.2));
      return light[0]*.2126+light[1]*.7152+light[2]*.0722>.31?night:ivory
    }
    function waves(base,amp,color,lines){
      for(let k=0;k<lines;k++){
        g.beginPath();
        for(let x=-W/2;x<W/2+10;x+=6){
          const y=base+k*10+amp*Math.sin(.009*x+2*t+.17*k)*Math.cos(.005*x-.11*k-t);
          g.lineTo(x,y);
        }
        g.strokeStyle=color;g.lineWidth=1.4;g.stroke();
      }
    }
    g.save();
    try{
      g.setTransform(box,0,0,box,w/2,h/2);
      rect(-W/2,-H/2,W,H,night);
      if(seconds<delay)return;
      if(id==='type'){
        sky();
        const a=ease(t/1.45), z=202-243*a;
        g.save();g.beginPath();g.rect(-W/2,-H/2,W,H/2+64);g.clip();
        for(let j=0;j<4;j++){
          g.globalAlpha=.26-j*.049;circle(0,z,166+19*j+8*a,accent,1);
        }
        g.globalAlpha=1;
        const sun=g.createLinearGradient(0,z-150,0,z+120);
        sun.addColorStop(0,accent);sun.addColorStop(1,'#ac3c27');
        circle(0,z,151+15*bass,sun);
        g.restore();
        rect(-W/2,64,W,H,night);
        for(let j=0;j<36;j++){
          const ix=50*Math.sin(j*.85+t*2), len=292*(1-j/38)*(.72+.23*Math.sin(j*2.3-t*3));
          g.globalAlpha=(1-j/36)*.5*a;
          rect(-len/2+ix,65+j*4,len,1.5,accent);
        }
        g.globalAlpha=1;
        waves(72,17+15*mid,'#448e93',Math.ceil(H/20));
        g.save();g.beginPath();g.rect(-W/2,-159,W,205);g.clip();
        g.shadowColor='rgba(26,22,15,.45)';g.shadowBlur=7;
        const ty=120-167*ease((t-.16)/.92);
        label(text,0,ty,106,ivory,700,true);
        g.restore();
        label(options.subtitle??(text===scene[2]?'T I D A L    S T U D I E S':''),0,-Math.min(H*.395,300),15,ivory,560);
      }else if(id==='count'){
        const pct=value*ease(t/1.9);
        for(let n=0;n<81;n++){
          const a=(n/80*1.54+.73)*Math.PI;
          const len=(n%10?12:27)+bass*12;
          g.save();g.rotate(a);
          rect(171,-1.7,len,3.4,n/80<pct/100?accent:'#274954');g.restore();
        }
        label(text,0,-66,22,teal,260);
        label(String(Math.round(pct)).padStart(2,'0'),0,15,112,ivory,250);
        label(options.subtitle??'示意数据',0,158,16,ivory,320);
      }else if(id==='interface'){
        const a=ease(t/.72),on=ease((t-1.22)/.5),m=ease((t-.27)/.95);
        g.save();g.translate(0,50*(1-a));g.globalAlpha=a;
        rect(-295,-166,590,332,ivory);
        label(text,-258,-109,32,night,324,true,'left');
        rect(-256,-55,512,1,'#bcc8b8');
        rect(132,-130,126,43,on>.5?teal:accent);
        label(options.subtitle||(on>.5?'已更新':'更新'),195,-109,17,on>.5?night:inkOn(accent),96);
        for(let i=0;i<36;i++){
          const len=16+(.5+.5*Math.sin(.24*i+on*3))*(70+12*bass+40*Math.cos(.33*i-t));
          rect(-255+14.28*i,124-len,9.6,len,i>=Math.round(on*36)?'#1c555e':accent)
        }
        g.translate(-164+391*m,130-215*m);
        const p=clamp((t-1.2)*2.3);
        if(p>0 && p<1){g.globalAlpha=1-p;circle(0,0,58*p,night,2);g.globalAlpha=1}
        g.beginPath();g.moveTo(0,0);g.lineTo(6,36);g.lineTo(15,23);g.lineTo(32,20);g.closePath();
        g.fillStyle=night;g.fill();g.strokeStyle=ivory;g.lineWidth=2;g.stroke();
        g.restore();
      }else if(id==='mask'){
        rect(-W/2,-H/2,W,H,ivory);circle(0,-42,98+7*bass,accent);waves(58,22,'#407980',Math.ceil(H/20));label(text,0,-188,55,night,610,true);
        if(options.subtitle){rect(-292,130,584,42,ivory);label(options.subtitle,0,151,17,night,552)}
        g.save();g.beginPath();g.arc(-W*.46+W*.46*ease(t/2),0,Math.hypot(W,H)*.56*ease((t-.28)/1.9),0,tau);g.clip();
        rect(-W/2,-H/2,W,H,night);circle(0,-42,98+7*bass,teal);circle(42,-71,83,night);waves(58,22,'#418c93',Math.ceil(H/20));
        circle(115,-117,9,accent);circle(150,-94,4,accent);label(text,0,-188,55,ivory,610,true);
        if(options.subtitle){rect(-292,130,584,42,night);label(options.subtitle,0,151,17,ivory,552)}g.restore();
      }else{
        sky();const s=ease(t/2.6);
        for(let i=19;i>=0;i--){
          const d=i+3-s*7.6;
          if(d<=0)continue;
          const r=(570+32*bass)/d, x=86*Math.sin(i*.27+t*.4)-75*s,y=45*Math.cos(i*.26+t);
          circle(x,y,r,i%5===0?accent:'#397b82',Math.max(1,r*.015));
          circle(x+r*Math.cos(i+t),y+r*Math.sin(i+t),r*.027,ivory);
        }
        g.globalAlpha=ease((t-1.02)/.82);
        const veil=g.createLinearGradient(0,-94,0,95);
        veil.addColorStop(0,'rgba(9,34,45,0)');veil.addColorStop(.22,night);
        veil.addColorStop(.78,night);veil.addColorStop(1,'rgba(9,34,45,0)');
        rect(-W/2,-94,W,189,veil);label(text,0,-6,79,ivory,726,true);
        label(options.subtitle??(text===scene[2]?scene[3]:''),0,72,13,teal,580);
      }
      if(levels){
        g.globalAlpha=.09*mid;
        const light=g.createRadialGradient(0,0,10,0,0,W*.58);
        light.addColorStop(0,'rgba(255,255,255,0)');light.addColorStop(1,accent);
        rect(-W/2,-H/2,W,H,light);
        for(let j=0;j<34;j++){
          const angle=t*.35+j*2.399963,dist=(.27+.17*((j*.71)%1)+high*.055)*Math.min(W,H);
          g.globalAlpha=(.25+.68*(j%7)/6)*high;
          circle(Math.cos(angle)*dist,Math.sin(angle)*dist,1.2+high*2.2,ivory);
        }
      }
    }finally{g.restore()}
  }
  window.CineJot={scenes,draw,themes};
})();
