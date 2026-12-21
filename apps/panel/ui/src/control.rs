use super::*;

pub(super) fn services(p: &Element,s: &State) {
    let c=node(p,"section","card","");
    node(&c,"h2","","Status integrasi");
    link(&c,"Buka App Manager","/api/control/ui#apps","button primary");
    node(&c,"p","muted","Status koneksi tidak membuktikan fungsi pipeline. Konfigurasi komponen melalui App Manager.");
    button(&c,"Refresh status","refresh","","");
    let rows=arr(&s.monitor,"services");
    if rows.is_empty(){node(&c,"p","muted","Waiting for first probe or refresh.");}
    for r in &rows {
        let line=node(&c,"div","line","");
        let left=node(&line,"div","","");
        node(&left,"strong","",&text(r,"id"));
        node(&left,"small","",&format!("{} · {}",text(r,"detail"),time(num(r,"checked"))));
        let right=node(&line,"div","tools","");
        state_badge(&right,&text(r,"status"));
        if let Some(ms)=r["latency_ms"].as_u64(){node(&right,"small","",&format!("{ms} ms"));}
        let url=text(r,"dashboard");
        if !url.is_empty(){safe_link(&right,"Open dashboard",&url);}
    }
    let c=node(p,"section","card","");
    node(&c,"h2","","Cakupan komponen");
    for r in arr(&s.monitor,"catalog"){
        let line=node(&c,"div","line","");
        let left=node(&line,"div","","");
        node(&left,"strong","",&format!("{}. {}",num(&r,"number"),text(&r,"name")));
        node(&left,"small","",&text(&r,"purpose"));
        let key=text(&r,"probe");
        let status=rows.iter().find(|x|text(x,"id")==key).map(|x|text(x,"status")).unwrap_or_else(||"MANUAL / NOT VERIFIED".into());
        state_badge(&line,&status);
    }
}
pub(super) fn guides(p:&Element,s:&State){
    let c=node(p,"section","card","");
    node(&c,"h2","","Validasi instalasi");
    link(&c,"Panduan Smart Installer","/api/control/ui#guide","button primary");
    let rows=arr(&s.monitor,"services");
    let stages=[("1. API startup","api"),("2. Database connection","database"),("3. Worker heartbeat","worker"),("4. FFmpeg","ffmpeg"),("5. n8n (optional)","n8n"),("6. 9Router (optional)","9router"),("7. FreeLLMAPI (optional)","freellmapi"),("8. Ollama (optional)","ollama")];
    let passed=stages[..4].iter().filter(|(_,id)|rows.iter().any(|x|text(x,"id")==*id&&text(x,"status")=="AVAILABLE")).count();
    progress(&c,(passed*100/4) as u64);
    for (name,id) in stages{
        let l=node(&c,"div","line","");
        node(&l,"span","",name);
        state_badge(&l,&rows.iter().find(|r|text(r,"id")==id).map(|r|text(r,"status")).unwrap_or_else(||"WAITING".into()));
    }
    node(&c,"p","muted","Progress covers four core runtime checks only; optional services and deployment tests are separate. Installation commands are run on the host, not as privileged web actions.");
    button(&c,"Refresh checks","refresh","","");
    for g in s.guides.as_array().into_iter().flatten(){
        let d=node(p,"details","card","");
        node(&d,"summary","",&text(g,"path"));
        let pre=node(&d,"pre","pre",&text(g,"content"));
        attr(&pre,"style","overflow-wrap:anywhere;white-space:pre-wrap;font:inherit");
    }
}
