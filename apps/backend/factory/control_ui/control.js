import {icon,componentIcon} from "./icons.mjs";
import {terminal,summarize,applyProbe} from "./operation-state.mjs";
const $=id=>document.getElementById(id);
const base='/api/control';
const selected=new Set();
let data=null, activePage='apps', polling=null, modalEpoch=0, submissionInFlight=false, refreshSequence=0;
const titles={profiles:'Profil & kapasitas',connections:'Koneksi & otomasi',apps:'Komponen & instalasi',operations:'Riwayat operasi',backup:'Backup & restore',security:'Keamanan akun',guide:'Panduan instalasi'};
const good=new Set(['HEALTHY','RUNNING','AVAILABLE','RUNTIME_PRESENT','REACHABLE','SUCCEEDED','CONNECTED','FILES_PRESENT','IMAGE_BUILT']);
const missing=new Set(['NOT_INSTALLED','NOT_CONFIGURED','REVIEW_REQUIRED','UNKNOWN','AGENT_OFFLINE','AUTH_REQUIRED','UNHEALTHY','EXITED','ERROR','LOCK_REQUIRED','NOT_READY']);
const managed=new Set(['service','model','build']);
const labels={CONNECTED:'Terhubung',HEALTHY:'Sehat',RUNNING:'Berjalan',AVAILABLE:'Tersedia',RUNTIME_PRESENT:'Runtime terdeteksi',REACHABLE:'Terjangkau',SUCCEEDED:'Berhasil',FILES_PRESENT:'File tersedia',IMAGE_BUILT:'Image tersedia',NOT_INSTALLED:'Belum terinstal',NOT_CONFIGURED:'Belum dikonfigurasi',REVIEW_REQUIRED:'Perlu review',UNKNOWN:'Belum diketahui',AGENT_OFFLINE:'Agen offline',AUTH_REQUIRED:'Perlu autentikasi',UNHEALTHY:'Tidak sehat',EXITED:'Berhenti',CREATED:'Dibuat',ERROR:'Error',LOCK_REQUIRED:'Perlu lock file',NOT_READY:'Belum siap',QUEUED:'Dalam antrean',FAILED:'Gagal',INTERRUPTED:'Terputus',STALE:'Data kedaluwarsa',NOT_AVAILABLE:'Tidak tersedia'};
const actionNames={install:'Instalasi',start:'Jalankan',stop:'Hentikan',restart:'Restart',check:'Verifikasi'};
const groups=['AI & otomasi','Multimedia & riset','Storage & publikasi','Production hardening'];
const groupColors=['violet','blue','green','amber'];

function element(tag,cls,content){const e=document.createElement(tag);if(cls)e.className=cls;if(content!==undefined)e.textContent=String(content);return e}
function button(label,fn,cls=''){const b=element('button',cls,label);b.type='button';b.addEventListener('click',fn);return b}
function badge(state){const name=String(state||'UNKNOWN');const b=element('span','badge '+(['QUEUED','RUNNING'].includes(name)?'active':good.has(name)?'good':['FAILED','UNHEALTHY','ERROR','INTERRUPTED'].includes(name)?'bad':'warn'),labels[name]||name.replaceAll('_',' '));b.title=name;return b}
function date(ts){return ts?new Date(ts*1000).toLocaleString('id-ID'):'—'}
function flash(message,success=false){$('alert').textContent=message;$('alert').hidden=!message;$('alert').classList.toggle('success',success)}
class RequestError extends Error{constructor(message,status=0){super(message);this.status=status}}
async function request(path,method='GET',body,timeout=25000){
  const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),timeout);
  try{
    const response=await fetch(base+path,{method,headers:{'X-Factory-Request':'1',...(body!==undefined?{'Content-Type':'application/json'}:{})},body:body===undefined?undefined:JSON.stringify(body),cache:'no-store',signal:controller.signal});
    if(response.status===401){location.assign('/');throw new RequestError('Sesi berakhir',401)}
    const result=await response.json().catch(()=>({detail:'HTTP '+response.status}));
    if(!response.ok)throw new RequestError(typeof result.detail==='string'?result.detail:JSON.stringify(result.detail),response.status);
    return result;
  }catch(e){if(e instanceof RequestError)throw e;throw new RequestError(e.name==='AbortError'?'Waktu tunggu API habis':'Koneksi ke API gagal')}
  finally{clearTimeout(timer)}
}
function showPage(page){
  if(!Object.hasOwn(titles,page))page='apps';
  activePage=page;document.querySelectorAll('.page').forEach(e=>e.hidden=e.id!==page);document.querySelectorAll('nav button').forEach(e=>{const active=e.dataset.page===page;e.classList.toggle('active',active);if(active)e.setAttribute('aria-current','page');else e.removeAttribute('aria-current')});
  $('page-title').textContent=titles[page];flash('');if(location.hash!=='#'+page)historyReplace(page); refresh().catch(e=>flash(e.message));
}
function historyReplace(page){window.history.replaceState(null,'','#'+page)}
document.querySelectorAll('nav button').forEach(e=>e.onclick=()=>showPage(e.dataset.page));
document.querySelectorAll('[data-go]').forEach(e=>e.onclick=event=>{event.preventDefault();showPage(e.dataset.go)});
window.addEventListener('hashchange',()=>showPage(location.hash.slice(1)));
let theme='system';try{theme=localStorage.getItem('tenrusl-theme')||localStorage.getItem('tenrusl-control-theme')||'system'}catch{}
if(!['system','light','dark'].includes(theme))theme='system';
function setTheme(){document.documentElement.dataset.theme=theme;$('theme').textContent='Tema: '+({system:'sistem',light:'terang',dark:'gelap'}[theme])}
$('theme').onclick=()=>{theme=['system','light','dark'][(['system','light','dark'].indexOf(theme)+1)%3];try{localStorage.setItem('tenrusl-theme',theme)}catch{}setTheme()};setTheme();
const formatMiB=n=>Number.isFinite(n)?(n/1024).toFixed(1)+' GiB':'—';
const canSelect=x=>managed.has(x.kind)&&x.state==='NOT_INSTALLED'&&x.id!=='ollama';
function getRows(){
  const q=$('search').value.trim().toLowerCase(),group=$('filter').value,filter=$('state-filter').value;
  return data.components.filter(x=>(!q||(x.name+' '+x.id+' '+x.note).toLowerCase().includes(q))&&(!group||x.group===group)&&(!filter||(filter==='managed'?managed.has(x.kind):filter==='available'?good.has(x.state):missing.has(x.state))));
}
function getOnline(){return Boolean(data?.agent?.online&&data.agent.docker_ready)}
function updateSelection(){
  $('batch').textContent='Instal pilihan ('+selected.size+')';$('batch').disabled=!selected.size||!getOnline()||submissionInFlight;
  $('clear-selection').disabled=!selected.size;
  $('select-visible').disabled=!getOnline()||selected.size>=8||!getRows().some(x=>canSelect(x)&&!selected.has(x.id));
  for(const box of document.querySelectorAll('[data-select-id]')){box.checked=selected.has(box.dataset.selectId);box.closest('.component').classList.toggle('is-selected',box.checked)}
}
function draw(){
  const agent=data.agent;const online=getOnline();
  $('agent').textContent=agent.online?(agent.docker_ready?'Online':'Docker error'):'Offline';$('agent-side').textContent=$('agent').textContent;
  $('agent-dot').className='dot '+(online?'':agent.online?'waiting':'offline');
  $('agent-note').textContent=online?'Siap menerima operasi':agent.online?'Docker belum siap':'Operasi baru dinonaktifkan';
  $('assistant').textContent=data.assistant==='LOCAL_READY'?'AI lokal siap':'Aturan standar';
  $('root').textContent=formatMiB(agent.root_free_mib);$('data').textContent=formatMiB(agent.data_free_mib);$('root-note').textContent=Number.isFinite(agent.root_free_mib)&&agent.root_free_mib<3072?'Di bawah cadangan 3 GiB':'Cadangan 3 GiB';
  $('detected').textContent=data.components.filter(x=>good.has(x.state)).length+' / '+data.components.length;
  for(const id of selected){if(!data.components.some(x=>x.id===id&&canSelect(x)))selected.delete(id)}
  const root=$('components');root.replaceChildren();const rows=getRows();
  $('result-count').textContent=rows.length+' dari '+data.components.length+' komponen · maksimal 8 pilihan per batch';
  for(const group of groups){
    const items=rows.filter(x=>x.group===group);if(!items.length)continue;
    const section=element('section','component-group');const gh=element('div','group-head');gh.append(element('span','group-indicator'),element('h3','',group),element('small','',items.length+' komponen'));section.append(gh);
    const grid=element('div','components');section.append(grid);root.append(section);
    for(const item of items){
      const card=element('article','component');const head=element('div','component-head');const appIcon=element('span','app-icon '+groupColors[groups.indexOf(group)]);appIcon.append(icon(componentIcon(item.id)));
      const info=element('div');info.append(element('h3','',item.name),badge(item.state));head.append(appIcon,info);card.append(head,element('p','',item.note||item.detail||'Periksa status layanan.'));
      if(item.probe){const probe=element('div','probe');probe.append(element('small','','Probe API'),badge(item.probe));card.append(probe)}
      const actions=element('div','actions');
      if(managed.has(item.kind)){
        card.append(element('small','budget','Budget '+(item.kind==='model'?'data':'root')+': '+item.budget_mib+' MiB · RAM '+item.ram_mib+' MiB'));
        if(item.state==='NOT_INSTALLED'){
          if(canSelect(item)){const l=element('label','checkline');const checkbox=element('input');checkbox.type='checkbox';checkbox.dataset.selectId=item.id;checkbox.disabled=!online;checkbox.setAttribute('aria-label','Pilih '+item.name);checkbox.onchange=()=>{if(checkbox.checked){if(selected.size>=8){checkbox.checked=false;flash('Maksimal 8 komponen per batch.');return}selected.add(item.id)}else selected.delete(item.id);updateSelection()};l.append(checkbox,element('span','','Pilih'));actions.append(l)}
          const b=button('Instal',()=>confirmOps([item],'install'),'primary');b.disabled=!online;actions.append(b);
        }else if(item.kind==='build'){actions.append(button('Detail build',()=>detail(item)))}
        else if(item.kind==='model'){const b=button('Periksa file',()=>confirmOps([item],'check'));b.disabled=!online;actions.append(b);const v=button('Verifikasi checksum',()=>confirmOps([item],'install'));v.disabled=!online;actions.append(v)}
        else if(!['AGENT_OFFLINE','UNKNOWN'].includes(item.state)){
          for(const action of ['EXITED','CREATED'].includes(item.state)?['start','check']:['restart','stop','check']){const b=button({start:'Start',restart:'Restart',stop:'Stop',check:'Periksa'}[action],()=>confirmOps([item],action));b.disabled=!online;actions.append(b)}
        }else actions.append(element('small','','Aktifkan agen host untuk mengelola.'));
      }else actions.append(button(item.kind==='external'?'Panduan konfigurasi':'Detail',()=>detail(item)));
      if(['9router','freellmapi','n8n'].includes(item.id))actions.append(button('Konfigurasi',()=>gateway(item)));
      else if(item.kind==='service')actions.append(button('Konfigurasi',()=>serviceConfig(item)));
      if(dashboard(item)){const a=element('a','button secondary','Dashboard ↗');a.href=dashboard(item);a.target='_blank';a.rel='noopener noreferrer';actions.append(a)}
      card.append(actions);grid.append(card);
    }
  }
  if(!rows.length)root.append(element('p','empty','Tidak ada komponen yang cocok. Ubah kata kunci atau filter.'));
  updateSelection();
}
$('select-visible').onclick=()=>{for(const x of getRows())if(canSelect(x)&&selected.size<8)selected.add(x.id);updateSelection()};
$('clear-selection').onclick=()=>{selected.clear();updateSelection()};
for(const id of ['search','filter','state-filter'])$(id).addEventListener(id==='search'?'input':'change',()=>data&&draw());
function openModal(title,desc=''){
  modalEpoch++;clearTimeout(polling);$('modal-title').textContent=title;$('modal-desc').textContent=desc;$('modal-body').replaceChildren();$('modal-actions').replaceChildren();if(!$('modal').open)$('modal').showModal();return modalEpoch
}
$('close').onclick=()=>$('modal').close();
$('modal').addEventListener('cancel',e=>{if(submissionInFlight)e.preventDefault()});
$('modal').addEventListener('close',()=>{modalEpoch++;clearTimeout(polling)});
function closeAction(){return button('Tutup',()=>$('modal').close())}
function detail(item){
  if(item.kind==='service')return serviceConfig(item);
  openModal(item.name,labels[item.state]||item.state);$('modal-body').append(element('p','',item.note||item.detail||'Periksa status layanan.'),element('p','muted',item.kind==='build'?'Build memerlukan lock file yang sudah direview; aktivasi runtime dilakukan pada maintenance window.':'Komponen ini tidak memiliki operasi otomatis untuk status tersebut. Ikuti panduan operator.'));
  $('modal-actions').append(closeAction(),button('Panduan',()=>{$('modal').close();showPage('guide')},'primary'))
}
function confirmOps(items,action){
  if(submissionInFlight)return;
  openModal(action==='install'?'Konfirmasi instalasi':'Konfirmasi operasi',items.length+' komponen · '+actionNames[action]);
  const list=element('div');for(const x of items){const row=element('div','operation-line');row.append(element('strong','',x.name),badge(x.state));list.append(row)}
  $('modal-body').append(list,element('p','inline-warning','Agen memeriksa disk, RAM dan konfigurasi. Tidak ada aktivasi provider berbayar atau publikasi otomatis.'));
  const start=button('Jalankan',()=>execute(items,action),'primary');$('modal-actions').append(button('Batal',()=>$('modal').close()),start);
  if(action==='install'){
    start.disabled=true;const check=element('p','muted','Menghitung kapasitas pilihan…');$('modal-body').append(check);
    const epoch=modalEpoch;
    request('/selection-plan','POST',{services:items.map(x=>x.id)}).then(p=>{
      if(epoch!==modalEpoch)return;
      check.textContent=(p.capacity_ok?'PASS':'HOLD')+' · root '+formatMiB(p.root_budget_mib)+' · data '+formatMiB(p.data_budget_mib)+' · RAM '+formatMiB(p.ram_mib)+' · termasuk cadangan.';
      for(const c of p.checks)if(!c.ok)check.append(document.createTextNode(' '+c.key+': '+(c.available??'tidak diketahui')+' / '+c.required+'.'));
      for(const b of p.blockers)check.append(document.createTextNode(' '+b.reason));
      start.disabled=!p.complete_ready;
    }).catch(e=>{if(epoch===modalEpoch)check.textContent='Preflight tidak tersedia: '+e.message;});
  }
}
function progressView(){
  const summary=element('div','progress-summary');const state=element('span','op-status','Menyiapkan…');const pct=element('span','','0%');summary.append(state,pct);const prog=element('progress');prog.max=100;prog.value=0;prog.setAttribute('aria-label','Progres tahapan operasi');
  const warn=element('p','inline-warning');warn.hidden=true;const table=element('div');const consoleEl=element('pre','console','Menunggu log dari agen…');consoleEl.setAttribute('aria-label','Log operasi');
  $('modal-body').append(summary,prog,warn,table,consoleEl);return{state,pct,prog,warn,table,consoleEl};
}
function showProgress(view,entries){
  const {finished,unresolved,percent,allSucceeded}=summarize(entries);
  view.state.textContent=finished+' / '+entries.length+' selesai';if(unresolved){view.state.prepend(element('span','spinner'));view.state.append(' · dipantau')}else if(entries.length){view.state.append(allSucceeded?' · Berhasil':' · Periksa hasil')}
  view.pct.textContent=percent+'%';view.prog.value=percent;view.table.replaceChildren();
  for(const x of entries){const row=element('div','operation-line');const left=element('div');left.append(element('strong','',x.name||x.service),element('small','',x.id?'ID '+x.id:'Belum dikirim'));row.append(left,badge(x.unavailable?'UNKNOWN':x.state));view.table.append(row)}
  const body=$('modal-body');const atEnd=body.scrollHeight-body.scrollTop-body.clientHeight<60;
  view.consoleEl.textContent=entries.map(x=>[x.name||x.service+' · '+x.action,labels[x.state]||x.state,...(x.logs||[]).map(l=>'['+date(l.time)+'] '+l.message),x.pollNote||''].filter(Boolean).join('\n')).join('\n\n')||'Belum ada permintaan.';
  if(atEnd)body.scrollTop=body.scrollHeight;
}
function monitor(entries,epoch,view,initialWarning=''){
  let transient=0;const diagnosed=new Set();
  const modalActions=$('modal-actions');
  function actions(paused=false){
    modalActions.replaceChildren(closeAction(),button('Riwayat',()=>{$('modal').close();showPage('operations')}));
    if(paused)modalActions.append(button('Lanjut pantau',()=>{transient=0;for(const x of entries){x.unavailable=false;x.missingCount=0}actions();tick()},'primary'));
  }
  actions();
  async function tick(){
    if(epoch!==modalEpoch)return;
    const targets=entries.filter(x=>!terminal.has(x.state)&&!x.unavailable);
    const results=await Promise.allSettled(targets.map(x=>request('/operations/'+encodeURIComponent(x.id),'GET',undefined,12000)));
    if(epoch!==modalEpoch)return;
    let errors=0;
    results.forEach((r,i)=>{if(applyProbe(targets[i],r))errors++});
    transient=errors?transient+1:0;
    const notes=[initialWarning,...entries.filter(x=>x.unavailable).map(x=>x.name+': '+x.pollNote)];
    if(errors&&entries.some(x=>!terminal.has(x.state)&&!x.unavailable))notes.push('Sebagian status belum dapat dibaca. Tidak ada permintaan instalasi yang dikirim ulang.');
    view.warn.textContent=notes.filter(Boolean).join(' ');view.warn.hidden=!view.warn.textContent;
    showProgress(view,entries);
    for(const x of entries.filter(x=>['FAILED','INTERRUPTED'].includes(x.state)&&!diagnosed.has(x.id))){diagnosed.add(x.id);addDiagnosis(x,epoch)}
    const pending=entries.some(x=>!terminal.has(x.state)&&!x.unavailable);
    if(!pending||transient>=5){
      if(transient>=5&&pending){view.state.textContent='Pemantauan dijeda · status terakhir tersimpan';view.warn.hidden=false;view.warn.textContent+=' Gunakan Lanjut pantau tanpa mengirim ulang operasi.'}
      actions(entries.some(x=>!terminal.has(x.state)));refresh().catch(()=>{});return
    }
    polling=setTimeout(tick,1800)
  }
  showProgress(view,entries);tick()
}
async function execute(items,action){
  if(submissionInFlight)return;const epoch=openModal('Operasi '+actionNames[action],'Permintaan instalasi diproses oleh agen host');submissionInFlight=true;$('close').disabled=true;const view=progressView();const entries=[];let warning='';
  try{
    for(const item of items){
      view.state.textContent='Mengirim '+item.name;view.state.prepend(element('span','spinner'));
      try{
        const op=await request('/operations','POST',{service:item.id,action,confirm:true},15000);
        entries.push({id:op.id,name:item.name,service:item.id,action,state:op.state||'QUEUED',progress:0,logs:[{time:Date.now()/1000,message:'Permintaan diterima API. Menunggu agen host.'}]});selected.delete(item.id);showProgress(view,entries);
      }catch(e){warning='Pengiriman '+item.name+' berhenti: '+e.message+'. Periksa riwayat sebelum mengulangi; permintaan sebelumnya tetap berjalan.';break}
    }
  }finally{submissionInFlight=false;$('close').disabled=false;if(data)updateSelection()}
  if(epoch!==modalEpoch)return;
  if(!entries.length){view.state.textContent='Belum ada konfirmasi penerimaan';view.warn.hidden=false;view.warn.textContent=warning||'Tidak ada operasi yang dikirim.';view.consoleEl.textContent='Lihat riwayat dan status agen sebelum mencoba lagi.';$('modal-actions').append(closeAction(),button('Riwayat',()=>{$('modal').close();showPage('operations')},'primary'));return}
  monitor(entries,epoch,view,warning)
}
$('batch').onclick=()=>{const items=data.components.filter(x=>selected.has(x.id)&&canSelect(x));if(items.length)confirmOps(items,'install')};
async function loadHistory(seq){
  const items=await request('/operations');if(seq!==refreshSequence||activePage!=='operations')return;
  const root=$('history');root.replaceChildren();
  for(const x of items){const row=element('div','row');const left=element('div');left.append(element('strong','',x.service+' · '+(actionNames[x.action]||x.action)),element('small','',date(x.updated||x.created)+' · '+x.id));row.append(left,badge(x.state),button('Buka log',()=>watch(x)));root.append(row)}
  if(!items.length)root.append(element('p','empty','Belum ada operasi. Pasang komponen melalui App Manager.'));
}
function watch(x){const epoch=openModal(x.service+' · '+(actionNames[x.action]||x.action),'Status dan log operasi');const view=progressView();monitor([{...x,name:x.service}],epoch,view)}
async function backups(seq){
  const result=await request('/backups');if(seq!==refreshSequence||activePage!=='backup')return;
  $('hours').value=String(result.hours);$('backup-now').disabled=!result.supported;$('schedule').hidden=!result.supported;
  const root=$('backups');root.replaceChildren();
  if(!result.supported){root.append(element('p','empty','Fitur ini hanya mendukung SQLite. PostgreSQL memerlukan pg_dump/restore terpisah.'));return}
  for(const x of result.items){
    const row=element('div','row');const description=element('div');description.append(element('strong','',x.id),element('small','',date(x.created)+' · '+x.reason+' · '+Math.ceil((x.files.json.bytes+x.files.sql.bytes)/1024)+' KiB'));row.append(description);
    const actions=element('div','actions');for(const fmt of ['sql','json']){const a=element('a','button secondary',fmt.toUpperCase());a.href=base+'/backups/'+encodeURIComponent(x.id)+'/'+fmt;a.download='';actions.append(a,button('Restore '+fmt.toUpperCase(),()=>confirmRestore(x,fmt)))}row.append(actions);root.append(row)
  }
  if(!result.items.length)root.append(element('p','empty','Belum ada snapshot. Gunakan Backup sekarang.'));
}
function confirmRestore(x,fmt){openModal('Restore database',x.id+' · '+fmt.toUpperCase());$('modal-body').append(element('p','inline-warning','Ini mengganti job, event, dan catatan publikasi saat ini. Snapshot pre-restore dibuat otomatis. File video tidak dipulihkan. Pastikan antrean kosong.'));$('modal-actions').append(button('Batal',()=>$('modal').close()),button('Restore database',()=>busyAction('Restore database',()=>request('/restore','POST',{id:x.id,format:fmt,confirm:true},180000)),'primary'))}
async function busyAction(title,fn){
  const epoch=openModal(title);const p=element('p','','Memproses…');p.prepend(element('span','spinner'));$('modal-body').append(p);
  try{const result=await fn();if(epoch===modalEpoch){p.textContent='Berhasil.';if(result.recovery_backup)p.append(' Backup sebelumnya: '+result.recovery_backup);$('modal-actions').append(closeAction())}await refresh()}
  catch(e){if(epoch===modalEpoch){p.textContent='Gagal: '+e.message;$('modal-actions').append(closeAction())}}
}
$('backup-now').onclick=()=>busyAction('Backup database',()=>request('/backups','POST',undefined,180000));
$('schedule').onsubmit=async e=>{e.preventDefault();try{await request('/backups/schedule','PUT',{hours:Number($('hours').value)});flash('Jadwal backup disimpan.',true)}catch(err){flash(err.message)}};
$('show-password').onchange=()=>{for(const id of ['current','new','repeat'])$(id).type=$('show-password').checked?'text':'password'};
$('password').onsubmit=async e=>{e.preventDefault();if($('new').value!==$('repeat').value){flash('Konfirmasi password tidak cocok');return}const submit=e.submitter;submit.disabled=true;try{await request('/password','POST',{current:$('current').value,new:$('new').value});e.target.reset();location.assign('/')}catch(err){flash(err.message)}finally{submit.disabled=false}};
async function refresh(){
  const seq=++refreshSequence;const page=activePage;
  if(page==='apps'){const result=await request('/status');if(seq===refreshSequence&&activePage===page){data=result;draw()}}
  else if(page==='operations')await loadHistory(seq);else if(page==='backup')await backups(seq);else if(page==='profiles')await loadProfiles(seq);else if(page==='connections')await loadConnections(seq)
}
$('refresh').onclick=()=>refresh().catch(e=>flash(e.message));$('refresh-ops').onclick=$('refresh').onclick;
document.querySelectorAll('[data-icon]').forEach(e=>e.append(icon(e.dataset.icon)));
showPage(location.hash.slice(1)||'apps');
setInterval(()=>{if(['apps','operations'].includes(activePage)&&!$('modal').open&&document.visibilityState==='visible'&&!document.activeElement?.matches('input,select,button'))refresh().catch(()=>{})},15000);
const defaultPorts={n8n:5678,'9router':20128,freellmapi:3001,searxng:8888};
function dashboard(item){
  if(!defaultPorts[item.id])return '';
  let port;try{port=Number(localStorage.getItem('tenrusl-port-'+item.id))}catch{}
  if(Number.isInteger(port)&&port>=1024&&port<=65535)return 'http://127.0.0.1:'+port+(item.id==='9router'?'/dashboard':'/');
  return /^https?:\/\//.test(item.dashboard||'')?item.dashboard:'http://127.0.0.1:'+defaultPorts[item.id]+'/';
}
function portField(item){
  if(!defaultPorts[item.id])return;
  const field=element('input');field.type='number';field.min='1024';field.max='65535';field.value=String(defaultPorts[item.id]);
  try{const v=localStorage.getItem('tenrusl-port-'+item.id);if(v)field.value=v}catch{}
  const label=element('label','','Port dashboard pada laptop (SSH tunnel)');label.append(field);
  const out=element('small','','Port tersimpan pada browser ini; tidak mengubah port host/Docker.');
  $('modal-body').append(label,out,button('Simpan port dashboard',()=>{const v=Number(field.value);if(!Number.isInteger(v)||v<1024||v>65535){out.textContent='Port harus 1024–65535';return}try{localStorage.setItem('tenrusl-port-'+item.id,String(v));out.textContent='Port tersimpan. Buka Dashboard.';if(data&&activePage==='apps')draw()}catch{out.textContent='Penyimpanan browser tidak tersedia.'}}));
}
function serviceConfig(item){
  openModal((item.name||item.id)+' · Konfigurasi','Endpoint internal tetap; tidak ada URL atau shell arbitrer.');
  $('modal-body').append(element('p','',item.note||item.detail||'Periksa status layanan.'));
  portField(item);
  if(item.id==='ollama')$('modal-body').append(element('p','inline-warning','Operator harus meninjau digest image, model lokal dan budget model di .env. Download model dan aktivasi worker perlu maintenance; jangan memakai model cloud.'));
  if(item.id==='llama')$('modal-body').append(element('p','muted','Model diagnosis bawaan sudah dipin. Tidak memerlukan API key.'));
  const result=element('p','muted','');$('modal-body').append(result);
  $('modal-actions').append(closeAction(),button('Periksa koneksi',async()=>{try{const x=await request('/connections/'+item.id);result.textContent=x.status+' · '+x.detail}catch(e){result.textContent=e.message}},'primary'));
}
function gateway(item){
  openModal((item.name||item.id)+' · Konfigurasi',item.id==='n8n'?'Buat API key dengan izin workflow yang diperlukan di Settings → n8n API.':'Token hanya digunakan pada endpoint internal monitoring.');
  const label=element('label','',item.id==='n8n'?'n8n API key':'API key Bearer');const field=element('input');field.type='password';field.autocomplete='off';field.placeholder='Masukkan token baru (tidak ditampilkan kembali)';label.append(field);const out=element('p','muted','');$('modal-body').append(label,out);portField(item);
  $('modal-actions').append(closeAction(),button('Uji koneksi',async()=>{const epoch=modalEpoch;try{const r=await request('/gateway/'+item.id+'/check','POST',undefined,45000);if(epoch===modalEpoch)out.textContent=r.status+(r.detail?' · '+r.detail:r.workflows?' · '+r.workflows.length+' workflow':'')}catch(e){out.textContent=e.message}}),button('Simpan token',async()=>{if(!field.value){out.textContent='Token wajib diisi';return}try{await request('/gateway/'+item.id,'PUT',{token:field.value});field.value='';out.textContent='Token tersimpan. Uji koneksi.'}catch(e){out.textContent=e.message}},'primary'),button('Hapus token',async()=>{if(!confirm('Hapus token tersimpan?'))return;try{await request('/gateway/'+item.id,'PUT',{token:''});field.value='';out.textContent='Token dikosongkan.'}catch(e){out.textContent=e.message}}));
}
async function loadProfiles(seq){
 const r=await request('/profiles');if(seq!==refreshSequence||activePage!=='profiles')return;
 const root=$('profile-list');root.replaceChildren();root.append(element('p','muted','Profil aktif: '+r.current+' · Estimasi tambahan dengan cadangan; bukan migrasi database.'));
 for(const p of r.profiles){
  const card=element('article','card profile-card');const head=element('div','section-head');head.append(element('h3','',p.profile),badge(p.complete_ready?'AVAILABLE':p.capacity_ok?'REVIEW_REQUIRED':'NOT_READY'));card.append(head,element('p','muted',p.db+' · '+p.cpus+' CPU · '+formatMiB(p.ram_mib)+' RAM'),element('strong','','Storage: '+formatMiB(p.root_budget_mib+p.data_budget_mib)+' (total estimasi)'));
  for(const c of p.checks)card.append(element('p','metric-hint',(c.ok===true?'✓ ':c.ok===false?'! ':'? ')+c.key+': '+(c.available??'—')+' / '+c.required));
  card.append(element('p','muted',p.targets.length?p.targets.map(x=>x.name).join(' · '):p.optional_ai?'Core + AI bersyarat':'Core'));
  if(p.optional_ai_budget)card.append(element('small','muted','AI opsional: +'+formatMiB(p.optional_ai_budget.root_mib)+' image / +'+formatMiB(p.optional_ai_budget.data_mib)+' model; minimum 4 GiB Docker RAM.'));
  if(p.profile==='full-components')card.append(element('small','muted',p.manual.length+' komponen memerlukan pengujian runtime, setup eksternal atau adapter terpisah.'));
  for(const b of p.blockers)card.append(element('p','inline-warning',b.id+': '+b.reason));
  card.append(element('pre','console','bash install.sh --profile '+p.profile+' --check-only'),element('small','muted','Instalasi baru: hapus --check-only setelah PASS.'));root.append(card)
 }
}
async function loadConnections(seq){
 const r=await request('/connections','GET',undefined,50000);if(seq!==refreshSequence||activePage!=='connections')return;
 const root=$('connection-list');root.replaceChildren();
 for(const x of r.probes){const row=element('div','row');const l=element('div');l.append(element('strong','',x.id),element('small','',x.detail));row.append(l,badge(x.status),button('Konfigurasi',()=>['n8n','9router','freellmapi'].includes(x.id)?gateway(x):serviceConfig(x)));root.append(row)}
 $('n8n-state').textContent=r.n8n.status+' · '+r.n8n.workflows.length+' workflow'+(r.n8n.complete?'':' · daftar belum lengkap');
 const wf=$('workflow-list');wf.replaceChildren();for(const x of r.n8n.workflows){const row=element('div','row');row.append(element('strong','',x.name),badge(x.active===true?'RUNNING':x.active===false?'CREATED':'UNKNOWN'));wf.append(row)}
 if(!r.n8n.workflows.length)wf.append(element('p','empty','Belum ada workflow yang dapat dibaca. Konfigurasikan API key n8n.'));
 const starter=$('starter-list');starter.replaceChildren();for(const x of r.starters){const row=element('div','row');row.append(element('strong','',x.name));const a=element('a','button','Unduh JSON');a.href=base+'/n8n/template/'+encodeURIComponent(x.id);row.append(a);const install=button('Impor ke n8n',async()=>{if(!confirm('Impor template tanpa aktivasi jadwal?'))return;install.disabled=true;try{const v=await request('/n8n/starter','POST',{name:x.id,confirm:true},45000);flash(v.status+' · '+(v.detail||''),v.status==='CREATED'||v.status==='EXISTS');await loadConnections(refreshSequence)}catch(e){flash(e.message)}finally{install.disabled=false}},'primary');install.disabled=r.n8n.status!=='CONNECTED'||!r.n8n.complete;row.append(install);starter.append(row)}
}
$('check-connections').onclick=()=>refresh().catch(e=>flash(e.message));
$('n8n-config').onclick=()=>gateway({id:'n8n',name:'n8n'});
async function addDiagnosis(op,epoch){
  if(epoch!==modalEpoch)return;
  const panel=element('section','diagnosis');panel.append(element('h3','','✦ Asisten troubleshooting'),element('small','',op.service+' · '+(labels[op.state]||op.state)));
  const info=element('p','muted','Menganalisis kategori error…');info.prepend(element('span','spinner'));panel.append(info);$('modal-body').append(panel);
  try{
    const result=await request('/operations/'+op.id+'/diagnose','POST',undefined,35000);if(epoch!==modalEpoch)return;
    info.textContent=(result.mode==='LOCAL_AI'?'AI lokal + rekomendasi terverifikasi':'Rekomendasi standar (AI tidak tersedia)')+' · '+result.code;
    panel.append(element('strong','',result.title),element('p','',result.recommendation));if(result.ai_note)panel.append(element('p','','Catatan AI: '+result.ai_note));
    panel.append(element('small','muted','Saran saja; tidak ada shell atau perbaikan otomatis. Verifikasi sebelum mengulang operasi.'));
  }catch(e){if(epoch===modalEpoch){info.textContent='Diagnosis gagal: '+e.message;panel.append(button('Coba diagnosis lagi',()=>{panel.remove();addDiagnosis(op,epoch)}))}}
}
