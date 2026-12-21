const $=id=>document.getElementById(id);
const base='/api/control';
const selected=new Set();
let data=null, activePage='apps', polling=null, modalEpoch=0, modalBusy=false;
const titles={apps:'Komponen & instalasi',operations:'Riwayat operasi',backup:'Backup & restore',security:'Keamanan akun',guide:'Panduan instalasi'};
const good=new Set(['HEALTHY','RUNNING','AVAILABLE','RUNTIME_PRESENT','REACHABLE','SUCCEEDED']);
const missing=new Set(['NOT_INSTALLED','NOT_CONFIGURED','REVIEW_REQUIRED','UNKNOWN','AGENT_OFFLINE','AUTH_REQUIRED','UNHEALTHY','EXITED','ERROR']);
function element(tag,cls,content){const e=document.createElement(tag);if(cls)e.className=cls;if(content!==undefined)e.textContent=String(content);return e}
function button(label,fn,cls=''){const b=element('button',cls,label);b.type='button';b.addEventListener('click',fn);return b}
function badge(state){return element('span','badge '+(good.has(state)?'good':state==='FAILED'||state==='UNHEALTHY'?'bad':'warn'),state.replaceAll('_',' '))}
function date(ts){return ts?new Date(ts*1000).toLocaleString('id-ID'):'—'}
function flash(message){$('alert').textContent=message;$('alert').hidden=!message}
async function request(path,method='GET',body){
  const response=await fetch(base+path,{method,headers:{'X-Factory-Request':'1',...(body!==undefined?{'Content-Type':'application/json'}:{})},body:body===undefined?undefined:JSON.stringify(body),cache:'no-store'});
  if(response.status===401){location.assign('/');throw Error('Sesi berakhir')}
  const result=await response.json().catch(()=>({detail:'HTTP '+response.status}));
  if(!response.ok)throw Error(typeof result.detail==='string'?result.detail:JSON.stringify(result.detail));
  return result;
}
function showPage(page){activePage=page;document.querySelectorAll('.page').forEach(e=>e.hidden=e.id!==page);document.querySelectorAll('nav button').forEach(e=>e.classList.toggle('active',e.dataset.page===page));$('page-title').textContent=titles[page];flash('');refresh().catch(e=>flash(e.message))}
document.querySelectorAll('nav button').forEach(e=>e.onclick=()=>showPage(e.dataset.page));
let theme=localStorage.getItem('tenrusl-control-theme')||'system';
function setTheme(){document.documentElement.dataset.theme=theme;$('theme').textContent='Tema: '+theme}
$('theme').onclick=()=>{theme=['system','light','dark'][(['system','light','dark'].indexOf(theme)+1)%3];localStorage.setItem('tenrusl-control-theme',theme);setTheme()};setTheme();
const formatMiB=n=>Number.isFinite(n)?(n/1024).toFixed(1)+' GiB':'—';
function draw(){
 const agent=data.agent; $('agent').textContent=agent.online?(agent.docker_ready?'Online':'Docker error'):'Offline';$('agent-side').textContent=$('agent').textContent;
 $('assistant').textContent=data.assistant==='LOCAL_READY'?'AI lokal siap':'Diagnosis standar';
 $('root').textContent=formatMiB(agent.root_free_mib);$('data').textContent=formatMiB(agent.data_free_mib);$('detected').textContent=data.components.filter(x=>good.has(x.state)).length+' / '+data.components.length;
 const root=$('components');root.replaceChildren();
 const q=$('search').value.trim().toLowerCase(),group=$('filter').value,filter=$('state-filter').value;
 const rows=data.components.filter(x=>(!q||(x.name+' '+x.note).toLowerCase().includes(q))&&(!group||x.group===group)&&(!filter||(filter==='managed'?['service','model','build'].includes(x.kind):filter==='available'?good.has(x.state):missing.has(x.state))));
 for(const item of rows){
   const card=element('article','component'); const head=element('div','component-head');head.append(element('h3','',item.name),badge(item.state));card.append(head,element('small','',item.group),element('p','',item.note));
   if(item.probe)card.append(element('small','','Probe API: '+item.probe));
   const actions=element('div','actions');
   if(['service','model','build'].includes(item.kind)){
     card.append(element('small','', 'Budget '+(item.kind==='model'?'data':'root')+': '+item.budget_mib+' MiB · RAM target: '+item.ram_mib+' MiB'));
     const online=agent.online&&agent.docker_ready;
     if(item.state==='NOT_INSTALLED'){
       if(item.id!=='ollama'){
         const checkbox=element('input');checkbox.type='checkbox';checkbox.checked=selected.has(item.id);checkbox.disabled=!online;checkbox.setAttribute('aria-label','Pilih '+item.name);checkbox.onchange=()=>{checkbox.checked?selected.add(item.id):selected.delete(item.id);$('batch').disabled=!selected.size||!online};actions.append(checkbox);
       }
       const b=button('Instal',()=>confirmOps([item],'install'),'primary');b.disabled=!online;actions.append(b);
     }else if(item.kind==='build'){actions.append(button('Detail build',()=>detail(item)))}else if(item.kind==='model'){const b=button('Verifikasi / unduh ulang',()=>confirmOps([item],'check'));b.disabled=!online;actions.append(b)}else if(item.state!=='AGENT_OFFLINE'&&item.state!=='UNKNOWN'){
       for(const action of item.state==='EXITED'||item.state==='CREATED'?['start','check']:['restart','stop','check']){
         const b=button({start:'Start',restart:'Restart',stop:'Stop',check:'Periksa'}[action],()=>confirmOps([item],action));b.disabled=!online;actions.append(b);
       }
     }else actions.append(element('small','','Aktifkan agen host untuk mengelola.'));
   }else actions.append(button(item.kind==='external'?'Panduan konfigurasi':'Detail',()=>detail(item)));
   if(['9router','freellmapi'].includes(item.id))actions.append(button('Konfigurasi API key',()=>gateway(item)));
   if(item.dashboard&&/^https?:\/\//.test(item.dashboard)){const a=element('a','','Buka dashboard');a.href=item.dashboard;a.target='_blank';a.rel='noopener noreferrer';actions.append(a)}
   card.append(actions);root.append(card);
 }
 if(!rows.length)root.append(element('p','muted','Tidak ada komponen yang cocok.'));
 $('batch').disabled=!selected.size||!agent.online||!agent.docker_ready;
}
function openModal(title,desc=''){modalEpoch++;$('modal-title').textContent=title;$('modal-desc').textContent=desc;$('modal-body').replaceChildren();$('modal-actions').replaceChildren();if(!$('modal').open)$('modal').showModal();return modalEpoch}
$('close').onclick=()=>$('modal').close();
$('modal').addEventListener('close',()=>{modalEpoch++;clearTimeout(polling);modalBusy=false});
function detail(item){openModal(item.name,'Status: '+item.state);$('modal-body').append(element('p','',item.note),element('p','muted','Komponen ini tidak memiliki operasi instalasi otomatis pada release ini. Ikuti panduan operator; tidak ada status sukses palsu.'));$('modal-actions').append(button('Tutup',()=>$('modal').close()))}
function confirmOps(items,action){
  openModal(action==='install'?'Konfirmasi instalasi':'Konfirmasi operasi',items.map(x=>x.name).join(', '));
  $('modal-body').append(element('p','','Agen akan menjalankan operasi terbatas. Instalasi tidak mengaktifkan provider berbayar atau publikasi otomatis.'),element('p','muted','Budget storage diperiksa lagi di server. Perintah dapat gagal dengan aman bila kapasitas atau konfigurasi tidak cukup.'));
  $('modal-actions').append(button('Batal',()=>$('modal').close()),button('Jalankan',()=>execute(items,action),'primary'));
}
async function execute(items,action){
 const epoch=openModal('Operasi '+action,'Permintaan masuk antrean agen');modalBusy=true;
 const consoleEl=element('pre','console','Mengirim permintaan…');const prog=element('progress');prog.max=100;prog.value=0;const state=element('p','','QUEUED');$('modal-body').append(state,prog,consoleEl);
 try{
  const ids=[]; for(const item of items){const op=await request('/operations','POST',{service:item.id,action,confirm:true});ids.push({id:op.id,name:item.name});selected.delete(item.id)}
  async function tick(){
   if(epoch!==modalEpoch)return;
   try{
    const results=await Promise.all(ids.map(async x=>({...x,...await request('/operations/'+x.id)})));
    if(epoch!==modalEpoch)return;
    const terminal=new Set(['SUCCEEDED','FAILED','INTERRUPTED']);const done=results.filter(x=>terminal.has(x.state));
    prog.value=Math.round(results.reduce((n,x)=>n+(terminal.has(x.state)?100:(x.progress||0)),0)/results.length);
    state.textContent=done.length+' / '+results.length+' selesai';
    if(done.length!==results.length){const sp=element('span','spinner');state.prepend(sp)}
    const atEnd=consoleEl.scrollHeight-consoleEl.scrollTop-consoleEl.clientHeight<50;
    consoleEl.textContent=results.map(x=>x.name+' — '+x.state+'\n'+(x.logs||[]).map(l=>'['+date(l.time)+'] '+l.message).join('\n')).join('\n\n');
    if(atEnd)consoleEl.scrollTop=consoleEl.scrollHeight;
    if(done.length===results.length){modalBusy=false;state.append(' · '+(results.every(x=>x.state==='SUCCEEDED')?'Berhasil':'Periksa error / interupsi'));refresh().catch(()=>{});for(const failed of results.filter(x=>x.state==='FAILED'||x.state==='INTERRUPTED'))addDiagnosis(failed,epoch);return}
   }catch(e){state.textContent='Koneksi sementara gagal: '+e.message+'; mencoba lagi'}
   polling=setTimeout(tick,1800);
  }tick();
 }catch(e){state.textContent=e.message;modalBusy=false}
}
$('batch').onclick=()=>{const items=data.components.filter(x=>selected.has(x.id)&&x.state==='NOT_INSTALLED'&&x.id!=='ollama');if(items.length)confirmOps(items,'install')};
for(const id of ['search','filter','state-filter'])$(id).addEventListener(id==='search'?'input':'change',()=>data&&draw());
async function history(){
 const items=await request('/operations');const root=$('history');root.replaceChildren();
 for(const x of items){const row=element('div','row');const left=element('div');left.append(element('strong','',x.service+' · '+x.action),element('small','',date(x.updated||x.created)));row.append(left,badge(x.state),button('Buka log',()=>watch(x)));root.append(row)}
 if(!items.length)root.append(element('p','muted','Belum ada operasi.'));
}
function watch(x){
 const epoch=openModal(x.service+' · '+x.action);const state=element('p');const prog=element('progress');prog.max=100;const pre=element('pre','console');$('modal-body').append(state,prog,pre);
 async function tick(){if(epoch!==modalEpoch)return;try{const result=await request('/operations/'+x.id);if(epoch!==modalEpoch)return;state.textContent=result.state;prog.value=result.progress||0;pre.textContent=(result.logs||[]).map(l=>'['+date(l.time)+'] '+l.message).join('\n');if(['SUCCEEDED','FAILED','INTERRUPTED'].includes(result.state)){if(result.state!=='SUCCEEDED')addDiagnosis(result,epoch);return}}catch(e){state.textContent=e.message}polling=setTimeout(tick,2000)}tick();
}
async function backups(){
 const result=await request('/backups');$('hours').value=String(result.hours);$('backup-now').disabled=!result.supported;$('schedule').hidden=!result.supported;
 const root=$('backups');root.replaceChildren();
 if(!result.supported){root.append(element('p','muted','Fitur ini hanya mendukung SQLite. PostgreSQL memerlukan pg_dump/restore terpisah.'));return}
 for(const x of result.items){
  const row=element('div','row');const description=element('div');description.append(element('strong','',x.id),element('small','',date(x.created)+' · '+x.reason+' · '+Math.ceil((x.files.json.bytes+x.files.sql.bytes)/1024)+' KiB'));row.append(description);
  const actions=element('div','actions');for(const fmt of ['sql','json']){const a=element('a','',fmt.toUpperCase());a.href=base+'/backups/'+x.id+'/'+fmt;a.download='';actions.append(a,button('Restore '+fmt.toUpperCase(),()=>confirmRestore(x,fmt)))}row.append(actions);root.append(row);
 }
 if(!result.items.length)root.append(element('p','muted','Belum ada snapshot.'));
}
function confirmRestore(x,fmt){openModal('Restore database',x.id+' · '+fmt.toUpperCase());$('modal-body').append(element('p','','Ini mengganti job, event, dan catatan publikasi saat ini. Snapshot pre-restore dibuat otomatis. File video tidak dipulihkan. Pastikan antrean kosong.'));$('modal-actions').append(button('Batal',()=>$('modal').close()),button('Restore database',()=>busyAction('Restore database',()=>request('/restore','POST',{id:x.id,format:fmt,confirm:true})),'primary'))}
async function busyAction(title,fn){
 const epoch=openModal(title);const p=element('p','','Memproses…');p.prepend(element('span','spinner'));$('modal-body').append(p);
 try{const result=await fn();if(epoch===modalEpoch){p.textContent='Berhasil.';if(result.recovery_backup)p.append(' Backup sebelumnya: '+result.recovery_backup);$('modal-actions').append(button('Tutup',()=>$('modal').close()));}await refresh()}catch(e){if(epoch===modalEpoch)p.textContent='Gagal: '+e.message}
}
$('backup-now').onclick=()=>busyAction('Backup database',()=>request('/backups','POST'));
$('schedule').onsubmit=async e=>{e.preventDefault();try{await request('/backups/schedule','PUT',{hours:Number($('hours').value)});flash('Jadwal disimpan.')}catch(err){flash(err.message)}};
$('password').onsubmit=async e=>{e.preventDefault();if($('new').value!==$('repeat').value){flash('Konfirmasi password tidak cocok');return}const submit=e.submitter;submit.disabled=true;try{await request('/password','POST',{current:$('current').value,new:$('new').value});e.target.reset();location.assign('/')}catch(err){flash(err.message)}finally{submit.disabled=false}};
async function refresh(){if(activePage==='apps'){data=await request('/status');draw()}else if(activePage==='operations')await history();else if(activePage==='backup')await backups()}
$('refresh').onclick=()=>refresh().catch(e=>flash(e.message));$('refresh-ops').onclick=$('refresh').onclick;
refresh().catch(e=>flash(e.message));
setInterval(()=>{if(activePage==='apps'&&!$('modal').open&&document.visibilityState==='visible')refresh().catch(()=>{});},15000);

function gateway(item){
 openModal(item.name+' · Monitoring','Token tidak ditampilkan kembali. Digunakan hanya untuk GET /v1/models pada service internal.');
 const label=element('label','','API key Bearer');const field=element('input');field.type='password';field.autocomplete='off';field.placeholder=item.credential_configured?'Token sudah tersimpan; masukkan pengganti':'Masukkan token';label.append(field);const out=element('p','muted','');$('modal-body').append(label,out);
 $('modal-actions').append(button('Uji koneksi',async()=>{try{const r=await request('/gateway/'+item.id+'/check','POST');out.textContent=r.status+' · '+r.detail}catch(e){out.textContent=e.message}}),button('Simpan token',async()=>{if(!field.value){out.textContent='Token wajib diisi';return}try{await request('/gateway/'+item.id,'PUT',{token:field.value});field.value='';out.textContent='Token tersimpan. Jalankan uji koneksi.'}catch(e){out.textContent=e.message}},'primary'),button('Hapus token',async()=>{if(!confirm('Hapus token monitoring tersimpan?'))return;try{await request('/gateway/'+item.id,'PUT',{token:''});field.value='';out.textContent='Token monitoring dikosongkan.'}catch(e){out.textContent=e.message}}));
}

async function addDiagnosis(op,epoch){
 if(epoch!==modalEpoch)return;
 const panel=element('section','diagnosis');panel.append(element('h3','','🧠 Asisten troubleshooting'),element('small','',''+op.service+' · '+op.state));
 const info=element('p','muted','Menganalisis kategori error…');panel.append(info);$('modal-body').append(panel);
 try{
  const result=await request('/operations/'+op.id+'/diagnose','POST');
  if(epoch!==modalEpoch)return;
  info.textContent=(result.mode==='LOCAL_AI'?'AI lokal + rekomendasi terverifikasi':'Rekomendasi standar (AI tidak tersedia)')+' · '+result.code;
  panel.append(element('strong','',result.title),element('p','',result.recommendation));
  if(result.ai_note)panel.append(element('p','','Catatan AI: '+result.ai_note));
  panel.append(element('small','muted','Saran saja; tidak ada shell atau perbaikan otomatis. Verifikasi sebelum mengulang operasi.'));
 }catch(e){info.textContent='Diagnosis gagal: '+e.message;panel.append(button('Coba diagnosis lagi',()=>{panel.remove();addDiagnosis(op,epoch)}));}
}
