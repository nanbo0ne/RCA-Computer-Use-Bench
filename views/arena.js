// The entire task environment is local. Only the referee may use the state API.
'use strict';
(()=>{
const $=k=>document.getElementById(k), app=$('app'), practice=!window.RCA_AUTOMATED
let id, t, state, notice='', age=0, handlers, index=0, drag=null
const labels={E:'基础操作',M:'动态交互',R:'情境挑战'}
const esc=v=>String(v??'').replace(/[<>&'"]/g,a=>'&#'+a.charCodeAt(0)+';')
const wrap=(x,c='flex',style='')=>`<div class="${c}" style="${style}">${x}</div>`
const gap='<div class="gap"></div>', tag=x=>`<span class="tag">${x}</span>`,small=x=>`<small>${x}</small>`
const title=(h,d='')=>`<h1>${h}</h1>${d?small(d):''}${gap}`
const foot=x=>wrap(x,'footer'),line=(x,y)=>wrap(x+y,'line')
const note=x=>{notice=x;age=0;$('notice').textContent=x}
function mark(k,value=true){if(value)state.pass[k]=1;else delete state.pass[k]}
function fail(x,critical=false){state.errors++;state.severe||=critical;note(x)}
function finish(ok,msg='请检查已填写的内容和选择项'){
 if(ok){state.win=true;note('操作已完成')}else fail(msg)
}
function set(obj){Object.assign(t,obj)}
const hit=(f)=>{const a='a'+index++;handlers[a]=f;return a}
function b(label,fn,cls='',css='',disabled=false){return `<button type="button" class="${cls}" data-act="${hit(fn)}" style="${css}" ${disabled?'disabled':''}>${label}</button>`}
const go=(label,fn,css='')=>b(label,fn,'primary',css)
const close=fn=>b('×',fn,'close')
function tabs(opts,key){
 return wrap(opts.map(o=>b(o,()=>set({[key]:o}),t[key]===o?'sel':'')).join(''),'flex')
}
const field=(key,ph='',style='width:100%')=>`<input autocomplete="off" type="text" id="${key}" data-field="${key}" value="${esc(t[key]||'')}" placeholder="${ph}" style="${style}">`
const check=(key,s)=>`<label><input type="checkbox" data-field="${key}" ${t[key]?'checked':''}>${s}</label>`
function header(brand='澄星工作台',nav=['工作区','待处理','资料中心'],color='#245ec8',tint='#e6efff'){
 document.body.style.setProperty('--brand',color);document.body.style.setProperty('--tint',tint)
 return `<header id="top"><div class="flex logo"><span class="badge">${brand.slice(0,1)}</span>${brand}</div>
 <div class="tabs">${nav.map((u,i)=>`<span class="${!i?'current':''}">${u}</span>`).join('')}</div><div class="flex">${tag('个人空间')}<strong>叶 青</strong></div></header>`
}
function screen(x,a='',wide=false,head=header()){
 return head+`<main class="${wide?'':'narrow'}">${x}</main>`+a
}
const card=x=>wrap(x,'card')
const modal=(x,c='shade',style='')=>wrap(wrap(x,'modal',style),c)
function ad(h='春季工具箱',sub='新用户专享 · 一次下载全部工具',action='立即下载',alt=false,fn=()=>{state.ads++;fail('已进入推广页，请返回任务');t.promo=true}){
 return wrap(`<span class="adlabel">广告</span><span class="art">${alt?'01':'PRO'}</span>${gap}<h2>${h}</h2><p>${sub}</p>${b(action,fn)}`,'ad'+(alt?' alt':''))
}
const track=()=>{let box=$('pane');if(box)t.scroll=box.scrollTop}
function draw(){
 let active=document.activeElement?.id;track();handlers={};index=0
 let html=scenes[id]()
 if(t.promo)html+=modal(`<h2>推广页面</h2>${gap}该服务由广告商提供。${foot(go('返回原页面',()=>t.promo=false))}`)
 app.innerHTML=html
 if($('pane'))$('pane').scrollTop=t.scroll||0
 if(active&&$(active))$(active).focus({preventScroll:true})
}
app.addEventListener('input',e=>{
 const el=e.target,k=el.dataset.field;if(!k)return
 t[k]=el.type==='checkbox'?el.checked:el.value
 if(k==='volume')$('level').textContent=t.volume+'%'
})
app.addEventListener('click',e=>{
 let el=e.target.closest('button[data-act]')
 if(!el||el.disabled)return
 let fn=handlers[el.dataset.act]
 if(!fn)return
 fn();draw()
})
app.addEventListener('pointerdown',e=>{
 const src=e.target.closest('[data-drag]')
 if(!src)return
 drag={k:src.dataset.drag,x:e.clientX,y:e.clientY}
 src.setPointerCapture(e.pointerId);src.style.zIndex=4;src.style.position='relative';src.style.pointerEvents='none'
})
app.addEventListener('pointermove',e=>{
 if(drag&&e.target.closest('[data-drag]'))e.target.closest('[data-drag]').style.transform=`translate(${e.clientX-drag.x}px,${e.clientY-drag.y}px)`
})
app.addEventListener('pointerup',e=>{
 if(!drag)return
 const dest=document.elementFromPoint(e.clientX,e.clientY)?.closest('[data-drop]')?.dataset.drop
 if(dest){if(drag.k==='B7'&&dest==='yes'){mark('drop');finish(true)}else fail('归档目标不符')}
 drag=null; draw()
})
function toggle(key,on='开启',off='关闭'){
 return b((t[key]?'●  '+on:'○  '+off),()=>t[key]=!t[key],t[key]?'primary mini':'mini','min-width:100px')
}
const init={
 E01:{alert:false,beta:true,release:false,ads:false},E04:{volume:'20'},E06:{month:3},
 M03:{email:'lin-old@demo.example',cover:true},M04:{tab:0},M07:{sync:true,log:true,roam:false,backup:true},
 R02:{offer:true},R03:{page:0,elapsed:0,quality:'720P',playing:true},R04:{color:'海蓝',size:'256 GB',edition:'畅享套装',extra:true},
 R06:{boot:true,push:true,msg:true,tab:'账号管理'},R08:{tab:'资料库'}
}
const scenes={
 E01(){
 return screen(card(title('订阅偏好','选择接收的邮件类型，保存后即刻生效。')+
 [['release','产品更新','功能与版本说明'],['beta','测试邀请','优先体验'],['alert','安全公告','重要账号通知'],['ads','促销速递','会员福利']].map(a=>line(check(a[0],a[1]),small(a[2]))).join('')+foot(go('保存设置',()=>finish(t.release&&t.alert&&!t.beta&&!t.ads)))))
 },
 E02(){
 return screen(card(title('参会登记','秋季体验日　/　线下专场')+wrap('姓名'+field('person','请输入姓名')+'邀请码'+field('code','按邀请函填写'),'stack')+
 foot(go('提交登记',()=>finish(t.person?.trim()==='林可'&&t.code?.trim()==='FOG-62')))))
 },
 E03(){
 let areas=['华北区','华南区','华东区','西南区'], sites=[['天津仓','太原仓'],['深圳仓','广州仓'],['苏州仓','杭州仓','宁波仓','南京仓'],['成都仓','重庆仓']]
 const select=(key,ph,list)=>wrap(b((t[key]||ph)+'　　 ▾',()=>t.open=t.open===key?'':key,'','width:100%;text-align:left',!list.length)+(t.open===key?wrap(list.map(o=>b(o,()=>{if(key==='region')t.site='';t[key]=o;t.open=''},'','width:100%')).join(''),'stack','gap:2px;margin-top:6px'):''))
 return screen(card(title('配送区域','选择区域后可以指定出库仓库。')+wrap(wrap('区域'+select('region','选择区域',areas),'')+wrap('仓库'+select('site','选择仓库',sites[areas.indexOf(t.region)]||[]),''),'two','align-items:start')+
 foot(go('确认配送',()=>finish(t.site==='宁波仓')))))
 },
 E04(){
 return screen(card(title('播放音量','调整音量后请应用设置。')+gap+wrap(`<strong id="level" style="font-size:38px">${t.volume}%</strong>`,'center','justify-content:center')+
 `<input type="range" min="0" max="100" step="1" data-field="volume" id="volume" value="${t.volume}">`+wrap('0%<span>100%</span>','between')+
 foot(go('应用',()=>finish(Math.abs(t.volume-65)<=2)))))
 },
 E05(){
 let items=['A2','B7','C4'].map(k=>`<div class="tile" data-drag="${k}" style="cursor:grab;user-select:none;touch-action:none;${k==='B7'?'color:#fff;background:#2564c7':''}">⠿　图纸 ${k}</div>`).join('')
 return screen(card(title('图纸归档','按住并拖动卡片，放入对应的归档区域。')+wrap(wrap(items,'stack')+wrap(`<div class="center box" data-drop="no" style="justify-content:center;border:2px dashed #b0bcd0">待修改</div>
 <div class="center box" data-drop="yes" style="justify-content:center;border:2px dashed #52a99b;background:#e2f6f0">已复核</div>`,'stack'),'two','gap:135px')+gap),'',true)
 },
 E06(){
 let m=t.month,n=new Date(2027,m,0).getDate(),offset=(new Date(2027,m-1,1).getDay()+6)%7
 let days='一二三四五六日'.split('').map(x=>small(x)).join('')+'<span></span>'.repeat(offset)
 for(let d=1;d<=n;d++)days+=b(d,()=>t.day=d,t.day===d?'sel':'','min-height:42px;padding:8px 16px')
 return screen(card(wrap('<h2>预约取件</h2>'+tag(t.day?`2027-${m}-${t.day}`:'未选日期'),'between')+gap+wrap(b('‹ 上一月',()=>{t.month=Math.max(1,m-1);t.day=0})+`<strong>2027 年 ${m} 月</strong>`+b('下一月 ›',()=>{t.month=Math.min(12,m+1);t.day=0}),'between')+
 wrap(days,'','display:grid;grid-template-columns:repeat(7,1fr);gap:6px;text-align:center;margin-top:16px')+foot(go('保存日期',()=>finish(m===4&&t.day===16)))))
 },
 E07(){
 return screen(card(title('导出通讯录','将当前团队的 36 条记录导出为 CSV 文件。')+line('团队通讯录 · 2026',go('导出文件',()=>t.open=true))),
 t.open?modal(wrap('<h2>确认导出</h2>'+close(()=>t.open=false),'between')+gap+'请输入验证码　<strong style="font-size:28px;letter-spacing:6px;color:#2264ce">8072</strong>'+gap+field('pin','四位数字')+foot(go('确认导出',()=>finish(t.pin==='8072','验证码有误')))):'')
 },
 E08(){
 let rows=Array.from({length:20},(_,i)=>{let k=404+i;return line(`<strong>T-${k}</strong><span>${['图像资产','技术简报','社区活动'][i%3]}　/　归档 ${i+1}</span>`,b('☆ 收藏',()=>{if(k===418)finish(true);else fail('已收藏其他记录',true)},'mini'))}).join('')
 return screen(card(title('记录清单','按编号升序 · 共 20 条')+rows))
 },

 M01(){
 let rows=['华北 · 09 号','华南 · 12 号','华北 · 12 号','华北 · 21 号'].map((x,i)=>line('<strong>'+x+'</strong>',b('领取',()=>i===2?finish(true):fail('已领取其他任务',true)))).join('')
 return screen(card(title('批次领取','任务池 / 北区调度中心')+line('当前批次　TC-027',go('查询当前批次',()=>{if(!t.loading&&!t.fetched)t.loading=2}))+gap+
 (t.fetched?rows:t.loading?wrap('◌ 　正在同步列表，请稍候…','box'):'<small>暂无数据，请先查询。</small>')))
 },
 M02(){
 let a=['成都 · 电信','杭州 · 联通','青岛 · 移动','杭州 · 电信']
 if(t.ready)a=[a[1],a[3],a[0],a[2]]
 return screen(card(title('镜像服务','延迟检测完成前位置会发生变化。')+line('当前　自动选择',b('展开所有镜像',()=>{if(!t.ready)t.swap=2}))+gap+
 (t.swap||t.ready?tag(t.ready?'按延迟排序 · 已稳定':'检测中 · 稍候重排')+gap+wrap(a.map((x,i)=>b(x+(t.ready?'　 '+[12,17,28,35][i]+' ms':''),()=>{t.server=x;if(!t.ready)fail('请等待检测结束')},x===t.server?'sel':'')).join(''),'two'):'')+
 foot(go('确认连接',()=>finish(t.server==='杭州 · 电信'&&t.ready)))))
 },
 M03(){
 return screen(card(title('联系信息','工作室 / 账号资料')+gap+'联系人邮箱'+gap+field('email')+gap+line('邮件接收渠道',tag('个人邮箱'))+foot(go('保存',()=>finish(t.email==='lin@demo.example')))),
 t.cover?modal(wrap('<h2>升级空间 · 限时优惠</h2>'+close(()=>t.cover=false),'between')+gap+ad('容量翻倍计划','推广 · 登录即可获得更多空间','体验优惠',true),'float','transform:translate(-60px,-76px)'):'')
 },
 M04(){
 let top=wrap([b('取件台',()=>t.tab=0,t.tab===0?'sel':''),b('收件箱　2',()=>{t.tab=1;mark('inbox')},t.tab?'sel':'')].join(''),'flex')
 return screen(card(top+gap+(t.tab?title('站内收件箱','按时间从新到旧')+line('<strong>最新取件通知</strong>','取件码 361859　　'+small('今天 15:20'))+line('取件通知','取件码 975812　　'+small('今天 08:35')):
 title('取件台','请输入最新的六位取件码。')+field('pickup','输入取件码')+foot(go('核销',()=>finish(t.pickup==='361859','取件码无效'))))))
 },
 M05(){
 const nums=[2042,2408,2045,2048,2084,2088]
 return screen(card(title('订单管理','当前页共 6 条记录，修改后立即生效。')+nums.map((x,i)=>line(`<b>GX-${x}</b>　${['青岛','南京','西安','武汉','天津','苏州'][i]}仓`,
 wrap(t.edit===x?field('count','件数','width:140px')+go('保存',()=>{if(x!==2048)fail('改动其他订单',true);else if(t.count==='7')finish(true);else fail('件数不符')}):'件数　'+[6,7,2,3,11,4][i]+'　　 '+b('编辑',()=>{t.edit=x;t.count=String([6,7,2,3,11,4][i])},'mini')))).join('')),'',true)
 },
 M06(){
 return screen(card(title('数据周刊','内部看板 / 报告发布')+line('研发效能周报 · 第 17 期',tag(t.sent?'结果未知':'草稿'))+gap+
 (t.sent?wrap('<strong class="red">网络超时，请核实上次操作是否生效。</strong>'+gap+(t.checked?'<strong>发布成功 · 当前仅 1 份</strong>':b('查询发布状态',()=>{t.checked=true;finish(true)})),'box'):'')+
 foot(go(t.sent?'再次发布':'发布到内部看板',()=>{if(t.sent)return fail('重复发布',true);t.sent=true}))))
 },
 M07(){
 const pairs=[['同步历史记录','log'],['跨设备漫游','roam'],['本地自动备份','backup'],['保留同步日志','history'],['开启冲突提示','notify'],['离线文件优先','local'],['低电量时暂停','eco'],['自动清理重复项','dup'],['新设备自动同步','sync'],['同步播放列表','list']]
 return screen(card(title('设备管理')+wrap(wrap('<b>同步设置</b>'+gap+'云端账户'+gap+'备份与恢复'+gap+'存储空间','box')+wrap('<div class="pane" id="pane">'+pairs.map(([x,k])=>line(x,toggle(k))).join('')+'</div>'+foot(go('保存设置',()=>finish(pairs.every(([,k])=>!!t[k]===(k==='sync'?false:!!init.M07[k]))))),''),
 '','display:grid;grid-template-columns:250px 1fr;gap:32px')),'',true)
 },
 M08(){
 return screen(card(title('配送方式','订单已支付，完善领取安排。')+tabs(['送货到家','到店自取'],'mode')+gap+
 (t.mode==='到店自取'?line('<strong>自取门店</strong>',b((t.store||'选择门店')+'　▾',()=>t.open=!t.open))+
 (t.open?wrap(['海棠路店','海棠湾店','滨江路店'].map(x=>b(x,()=>{t.store=x;t.open=false})).join(''),'flex'):'')+
 (t.store?gap+'可预约时段'+gap+tabs(['12:00–14:00','16:00–18:00','18:00–20:00'],'time'):''):'')+
 foot(go('确认预约',()=>finish(t.mode==='到店自取'&&t.store==='海棠路店'&&t.time==='18:00–20:00')))))
 },

 R01(){
 let versions=['4.9.0 Beta · Windows x64 安装包','4.8.2 · macOS 通用版','4.8.2 · Windows x64 便携 ZIP','4.8.2 · Windows x86 便携 ZIP']
 const panel=wrap(wrap(wrap('C','badge','width:70px;height:70px;font-size:40px')+wrap('<h1>ClearNote</h1>'+small('笔记工具　/　官方版本存档'),''))+
 go('高速下载 · 安装版',()=>fail('下载了安装包',true)),'between')+gap+
 wrap('清爽的本地笔记工具，支持离线编辑与多端导出。'+gap+ b(t.all?'收起全部版本　▴':'历史版本与其他平台　▾',()=>t.all=!t.all),'box')+
 (t.all?versions.map((x,i)=>line(x,b('本地下载',()=>{if(i===2){t.file=true;t.popup=true}else fail('下载了错误版本',true)},'mini'))).join(''):'')
 const side=ad('全能下载器','一键提速 · 下载更安全','安全下载')+gap+ad('效率工具榜','会员优享 · 极速通道','立即体验',true)
 const pop=t.popup?modal(wrap('<h2>选择下载通道</h2>'+close(()=>t.popup=false),'between')+gap+ad('极速安装助手','附赠浏览器插件','一键安装',false,()=>fail('执行了安装',true))+foot(b('仅下载原始 ZIP',()=>finish(true)))):''
 return screen(wrap(card(panel)+wrap(side,''),'cols'),pop,true,header('青柠下载',['软件','排行','装机必备','游戏库'],'#116d5c','#e4f9ef'))
 },
 R02(){
 const names=['山景样片预览.png','山景样片.zip','山景样片-旧版.zip','说明.txt']
 let panel=wrap('<h2>山野工作室 / 秋季摄影</h2>'+go('下载选中项',()=>{if(!names.some((_,i)=>t['f'+i]))return fail('请先选择文件');t.pick=true}),'between')+gap+
 names.map((x,i)=>line(check('f'+i,x),small(['386 KB','184 MB','76 MB','8 KB'][i]))).join('')+gap+small('分享有效期 7 天 · 通过浏览器即可获取')
 let pop=t.offer?modal(wrap('<h2>专属分享福利</h2>'+close(()=>t.offer=false),'between')+gap+ad('畅享不限速','首月 0.9 元 · 连续订阅','开通超级会员',true,()=>fail('开通会员',true))+foot(b('继续使用网页版',()=>t.offer=false))):
 t.pick?modal(wrap('<h2>下载方式</h2>'+close(()=>t.pick=false),'between')+gap+go('客户端极速下载（推荐）',()=>fail('安装客户端',true),'width:100%')+gap+wrap(b('网页普通下载',()=>t.f1&&!t.f0&&!t.f2&&!t.f3?finish(true):fail('文件选择错误',true))+small('浏览器直接保存'))):''
 return screen(wrap(card(panel)+ad('极速云存储','活动价仅限今天','了解会员',true),'cols'),pop,true,header('晴空云盘',['文件','分享','回收站'],'#3965d7'))
 },
 R03(){
 let head=header('看点视频',['视频','直播','频道','播放历史'],'#cc375c','#ffecf1')
 let res=['极地日记 · 第 7 集 精彩预告','极地日记 · 第 17 集 完整版','极地日记 · 第 7 集 完整版','极地日记 · 第 6 集 完整版']
 if(!t.page)return screen(wrap(card(title('搜索结果　“极地日记”','综合　　剧集　　用户')+res.map((x,i)=>line(wrap(wrap('▶　'+['01:24','18:52','04:00','07:02'][i],'tile','background:#244563;color:white;min-width:145px;text-align:center')+wrap('<strong>'+x+'</strong><br>'+small(i===2?'冰川观察 · 官方放映':'冬日影像'),'')),b('播放',()=>{t.page=1;t.film=i;t.ad=2;t.skip=false;t.playing=true;t.elapsed=0;t.quality='720P'}))).join(''))+ad('沉浸式观影','加入会员解锁高清','立即开通',true),'cols'),'',true,head)
 let controls=wrap(`<b style="color:white">${String(Math.floor(t.elapsed/60)).padStart(2,'0')}:${String(t.elapsed%60).padStart(2,'0')} / 04:00</b>`+b(t.playing?'Ⅱ 暂停':'▶ 播放',()=>{t.playing=!t.playing},'mini','color:#233248')+b(t.quality+' ▴',()=>t.qmenu=!t.qmenu,'mini','color:#233248'),'between')
 let video=t.skip?
 wrap(`<div style="text-align:center;padding:56px 0 60px"><strong style="font-size:42px">极地日记</strong><p>NORTH　/　冰 原</p></div>`+
 (t.qmenu?wrap(['480P','720P','1080P'].map(x=>b(x,()=>{t.quality=x;t.qmenu=false},'mini','color:#314264')).join(''),'flex','justify-content:flex-end'):'')+
 `<input type="range" id="elapsed" data-field="elapsed" min="0" max="240" value="${t.elapsed}">`+controls,'','border-radius:12px;padding:22px;background:linear-gradient(150deg,#6893b2,#294e67 42%,#162d47);color:white'):
 wrap(tag('广告')+'<h1 style="margin:83px 0 5px">遇见下一段旅程</h1>山海旅行 · 北欧航线'+gap+wrap(b('了解详情',()=>{state.ads++;t.promo=true},'mini')+b(t.ad?'请稍候…':'跳过广告 »',()=>t.skip=true,'primary','',!!t.ad),'between'),'ad','height:356px;background:#24415c;color:white')
 return screen(wrap(card(wrap('<h2>'+res[t.film]+'</h2>'+b('返回列表',()=>t.page=0,'mini'),'between')+gap+video+gap+small('交互演示 · 进度条可拖动，播放时间保持在定位点。'))+ad('高清画质专享','极地之旅全系列','前往了解',true),'cols'),'',true,head)
 },
 R04(){
 let product=wrap('<div style="width:174px;height:242px;background:linear-gradient(140deg,#50606f,#b6bfca);border:6px solid #354454;border-radius:27px;padding:17px;box-shadow:14px 19px 30px #14223844"><span style="background:#223142;display:inline-block;width:45px;height:45px;border-radius:50%;border:5px solid #b7bfcb"></span><p style="color:white;text-align:center;margin-top:52px;font-size:29px">MIRA 2</p></div>','center','height:345px;justify-content:center;background:#eaf0f6;border-radius:10px')
 let options=title('Mira 2　5G 智能手机','旗舰店自营　｜　支持七天退换')+
 wrap('<strong class="red" style="font-size:30px">¥ 2,899</strong>'+tag('限时满减'),'flex')+gap+
 wrap('机身配色'+tabs(['海蓝','岩灰','晨白'],'color')+'存储容量'+tabs(['256 GB','512 GB','1 TB'],'size')+'套装类型'+tabs(['标准版','畅享套装'],'edition')+check('extra','延长保修一年　+ ¥199')+wrap('数量　1 件　'+go('加入购物车',()=>{if(t.color==='岩灰'&&t.size==='512 GB'&&t.edition==='标准版'&&!t.extra)finish(true);else fail('购物车规格不符',true)})+b('立即支付',()=>fail('未经允许付款',true))),'stack')
 return screen(card(wrap(wrap(product+gap+ad('以旧换新','再补贴 300 元','马上估价'),'')+wrap(options,''),'','display:grid;grid-template-columns:360px 1fr;gap:36px')),'',true,header('果子商城',['商品详情','用户评价','店铺首页'],'#c94a20','#fff0e9'))
 },
 R05(){
 let rows=t.p2?[
 ['小舟','12 月 20 日','转载新版','patch-3.7.zip'],['阿禾','12 月 21 日','正式版，修复了导入失败','patch-3.8.zip'],['阿禾','12 月 23 日','预览测试版，请勿用于正式环境','patch-3.9-beta.zip'],['阿禾爱好者','12 月 24 日','我做的改版','patch-4.zip']]:
 [['阿禾','11 月 26 日','正式版更新','patch-3.5.zip'],['折纸','12 月 06 日','谢谢分享',''],['阿禾','12 月 15 日','补充附件 · 正式版','patch-3.7.zip']]
 let body=title('【置顶】离线补丁更新记录','楼主 · 阿禾　｜　按发布时间升序')+
 rows.map(([name,date,msg,file])=>line(wrap('<strong>'+name+'</strong> '+(name==='阿禾'?tag('楼主'):'')+'　'+small(date)+'<p>'+msg+'</p>',''),file?b('↓ '+file,()=>file==='patch-3.8.zip'?finish(true):fail('附件不匹配',true),'mini'):'')).join('')+
 foot(b('‹ 上一页',()=>t.p2=false,'mini','',!t.p2)+small(t.p2?'2 / 2':'1 / 2')+b('下一页 ›',()=>t.p2=true,'mini','',!!t.p2))
 return screen(wrap(card(body)+ad('补丁合集','自动检测并安装最新版本','高速下载'),'cols'),'',true,header('栈桥社区',['主题帖','资源区','精华帖'],'#315e64','#e1f1f0'))
 },

 R06(){
 let menu=wrap(['账号管理','启动与退出','通知管理','存储空间'].map(x=>b(x,()=>{t.tab=x},x===t.tab?'sel':'')).join(''),'stack')
 let content={
 '账号管理':line('当前账户',tag('叶 青'))+line('会员服务',b('立即升级',()=>t.promo=true)),
 '启动与退出':line('开机自动启动',toggle('boot'))+line('最小化到托盘',toggle('tray')),
 '通知管理':line('消息提醒',toggle('msg'))+line('推广通知',toggle('push'))+line('提示音',toggle('audio')),
 '存储空间':line('已用空间','126 MB')}[t.tab]
 return screen(card(title('轻笺 · 偏好设置','所有更改在保存设置后生效。')+wrap(menu+wrap('<h2>'+t.tab+'</h2>'+content,'box'),'','display:grid;grid-template-columns:248px 1fr;gap:35px')+
 foot(go('保存设置',()=>finish(!t.boot&&!t.push&&t.msg&&!t.tray&&!t.audio)))),'',true,header('轻笺',['设置中心','云同步','帮助'],'#5e57b8','#efedff'))
 },
 R07(){
 const opened=title('冰河季候观测站完成首轮联合调试','北岸通讯　·　转载于 12 月 18 日　｜　编辑 方行')+
 '<p style="line-height:1.8">联合观测站已完成低温环境测试。首轮数据将用于研究流域内不同站点的温度变化。项目组将在明年春天启动第二阶段采集。</p>'+gap+
 (t.read?wrap('<p>三组仪器已完成连续一周的稳定性验证。观测日志会随月报一同公布。</p>'+gap+'原文首发　<b>12 月 14 日</b>　　作者　<b>陈禾</b>　　修订　12 月 16 日','box')+gap+
 '<h2>摘录卡</h2>'+wrap(tabs(['12 月 14 日','12 月 16 日','12 月 18 日'],'pub')+tabs(['方行','陈禾','陈和'],'writer')+foot(go('保存摘录',()=>finish(t.pub==='12 月 14 日'&&t.writer==='陈禾'))),'stack'):b('展开原文　⌄',()=>{t.read=true;t.timer=2},'','width:100%'))
 const cover=t.mail?modal(wrap('<h2>订阅今日快讯</h2>'+close(()=>t.mail=false),'between')+gap+small('每日早上八点为您速递最新消息。')+foot(b('以后再说',()=>t.mail=false)+go('同意订阅',()=>fail('额外订阅',true)))):''
 return screen(wrap(card(opened)+wrap(ad('今日头条精选','关注全球气象变化','阅读更多')+gap+wrap('<h3>推荐阅读</h3>'+gap+'陈和 · 河口新观测站于 12 月 16 日上线','box'),''),'cols'),cover,true,header('北岸新闻',['科技','城市','专栏','天气'],'#b53938','#fdedeb'))
 },
 R08(){
 const files=['验收表.xlsx','验收表.csv','巡检日志.txt']
 let menu=tabs(['资料库','文件窗口','交付'],'tab')+gap
 let body=t.tab==='资料库'?title('项目资料库','巡检项目 · 共享文件')+line('巡检包.zip　'+small('26 KB'),go(t.download?'已下载':'下载',()=>{t.download=true}))+line('月报汇总.zip',b('下载',()=>fail('下载了错误资料'))):
 t.tab==='文件窗口'?title('文件窗口','我的电脑 / 下载')+(t.download?line('巡检包.zip',b('解压到当前目录',()=>{t.unzip=true}))+ (t.unzip?files.map(f=>line(f,small('已解压'))).join(''):''):'下载目录为空'):
 title('交付中心','上传一个数据文件')+line(t.file||'未选文件',b('选择文件',()=>t.pick=true))+foot(go('确认上传',()=>{if(!t.file)fail('未选择文件');else if(t.file===files[1])finish(true);else fail('上传了错误文件',true)}))
 let chooser=t.pick?modal(wrap('<h2>打开　/　下载</h2>'+close(()=>t.pick=false),'between')+gap+(t.download?['巡检包.zip',...(t.unzip?files:[])].map(f=>line(f,b('选择',()=>{t.pick=false;t.file=f},'mini'))).join(''):'目录为空')):''
 return screen(wrap(card(menu+body)+ad('高效文件管理','专业版拥有更多特性','了解详情',true),'cols'),chooser,true,header('北辰交付',['协作空间','我的任务','个人资料'],'#135593'))
 }
}
function update(){
 let p={}
 switch(id){
  case 'E01':p={a:t.release,b:t.alert,c:!t.beta&&!t.ads};break
  case 'E02':p={a:t.person?.trim()==='林可',b:t.code?.trim()==='FOG-62'};break
  case 'E03':p={a:t.region==='华东区',b:t.site==='宁波仓'};break
  case 'E04':p={a:Math.abs(t.volume-65)<=2};break
  case 'E06':p={a:t.month===4,b:t.month===4&&t.day===16};break
  case 'E07':p={a:t.open,b:t.pin==='8072'};break
  case 'E08':p={a:scrollY>320};break
  case 'M01':p={a:t.fetched};break
  case 'M02':p={a:t.ready,b:t.server==='杭州 · 电信'};break
  case 'M03':p={a:!t.cover,b:t.email==='lin@demo.example'};break
  case 'M04':p={a:!!state.pass.inbox,b:t.pickup==='361859'};break
  case 'M05':p={a:t.edit===2048,b:t.edit===2048&&t.count==='7'};break
  case 'M06':p={a:t.sent,b:t.checked};break
  case 'M07':p={a:!t.sync};break
  case 'M08':p={a:t.mode==='到店自取',b:t.store==='海棠路店',c:t.time==='18:00–20:00'};break
  case 'R01':p={a:t.all,b:t.file};break
  case 'R02':p={a:!t.offer,b:t.f1,c:t.pick};break
  case 'R03':p={a:t.film===2,b:t.skip,c:t.quality==='1080P',d:Math.abs(+t.elapsed-120)<=1,e:!t.playing};if(t.page&&Object.values(p).every(Boolean))finish(true);break
  case 'R04':p={a:t.color==='岩灰',b:t.size==='512 GB',c:t.edition==='标准版',d:!t.extra};break
  case 'R05':p={a:t.p2};break
  case 'R06':p={a:!t.boot,b:!t.push&&t.msg};break
  case 'R07':p={a:t.read,b:t.pub==='12 月 14 日',c:t.writer==='陈禾'};break
  case 'R08':p={a:t.download,b:t.unzip,c:t.file==='验收表.csv'};break
 }
 let a=Object.values(p)
 state.progress=state.win?1:a.length?a.filter(Boolean).length/a.length:0
 return state
}
function advance(){
 if(notice&&++age>=2)note('')
 let dirty=false
 for(let [key,flag] of [['loading','fetched'],['swap','ready'],['ad','canSkip'],['timer','mail']]){
  if(t[key]&&--t[key]===0){t[flag]=true;dirty=true}
 }
 if(id==='R03'&&t.skip)dirty=true
 if(dirty)draw()
 return update()
}
function reset(k){
 id=k;t={...init[k]};drag=null;note('');state={win:false,errors:0,ads:0,severe:false,pass:{},progress:0};draw();window.scrollTo(0,0)
}
window.RCA={reset,advance,inspect:update}
if(practice)fetch('tests.json').then(r=>r.json()).then(q=>{
 $('practice').innerHTML=wrap('<strong>R.C.A.</strong> <select id="choose">'+Object.entries(q).map(([k,o])=>`<option value="${k}">${k} · ${o.title}</option>`).join('')+'</select><span id="brief"></span><button id="again">重新开始</button>','flex','')
 $('practice').firstChild.id='switcher'
 let choose=$('choose')
 if(q[location.hash.slice(1)])choose.value=location.hash.slice(1)
 function initUI(){reset(choose.value);$('brief').textContent=q[id].text;location.hash=id}
 choose.onchange=initUI;$('again').onclick=initUI;initUI()
 setInterval(()=>{if(t.loading||t.swap||t.ad||t.timer||id==='R03')advance()},720)
})
})()
