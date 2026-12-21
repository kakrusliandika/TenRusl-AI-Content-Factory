//! First-party browser UI is entirely Rust; DOM nodes are constructed through web-sys.
mod control;
use serde_json::{json, Value};
use std::{cell::RefCell, rc::Rc};
use wasm_bindgen::{prelude::*, JsCast};
use wasm_bindgen_futures::{spawn_local, JsFuture};
use web_sys::{
    Document, Element, Event, HtmlInputElement, HtmlSelectElement, HtmlTextAreaElement, Request,
    RequestInit, Response,
};

const PLATFORMS: [&str; 6] = [
    "youtube",
    "tiktok",
    "facebook",
    "instagram",
    "threads",
    "snackvideo",
];
const ACTIVE: [&str; 4] = ["DRAFT_QUEUED", "DRAFTING", "RENDER_QUEUED", "RENDERING"];
const CSS: &str = r#":root{font-family:Inter,ui-sans-serif,system-ui,-apple-system,sans-serif;color:#dfe8f6;background:#0c1220;--bg:#0c1220;--surface:#131d2d;--surface2:#19273b;--line:#2a3a50;--text:#e3ecfa;--muted:#95a8bf;--accent:#57d4b7;--accentText:#082c24;--danger:#ff9a9a;--shadow:0 8px 28px #07101c40;color-scheme:dark} :root[data-theme=light]{--bg:#f2f5fa;--surface:#fff;--surface2:#e9eff7;--line:#d1dce9;--text:#172b42;--muted:#4e6078;--accent:#087d69;--accentText:#fff;--danger:#a52532;--shadow:0 8px 24px #1e355410;color-scheme:light}@media(prefers-color-scheme:light){:root[data-theme=system]{--bg:#f2f5fa;--surface:#fff;--surface2:#e9eff7;--line:#d1dce9;--text:#172b42;--muted:#4e6078;--accent:#087d69;--accentText:#fff;--danger:#a52532;--shadow:0 8px 24px #1e355410;color-scheme:light}} *{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--text);line-height:1.5}button,input,select,textarea{font:inherit}button,.button,select{cursor:pointer} button,.button, input,select,textarea{border:1px solid var(--line);border-radius:9px;background:var(--surface2);color:var(--text);padding:10px 13px}button:hover,.button:hover{border-color:var(--accent)}button:disabled{opacity:.45;cursor:not-allowed}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:3px}a{color:var(--accent);overflow-wrap:anywhere}button.primary{background:var(--accent);color:var(--accentText);border:1px solid var(--accent);font-weight:700}.shell{display:grid;grid-template-columns:245px minmax(0,1fr);min-height:100vh}aside{background:var(--surface);border-right:1px solid var(--line);padding:24px 14px;display:flex;flex-direction:column;gap:30px;position:sticky;top:0;height:100vh}.brand{display:flex;align-items:center;gap:12px;padding:0 8px;font-size:18px}.logo{background:linear-gradient(145deg,#68efd2,#0da489);border-radius:12px;color:#082c24;font-weight:900;font-size:24px;width:42px;height:42px;display:grid;place-items:center;flex:none}small{display:block;color:var(--muted);font-size:12px}.brand small{letter-spacing:.04em;font-size:12px}nav{display:grid;gap:5px}nav button{display:flex;align-items:center;text-align:left;gap:12px;background:none;border-color:transparent;color:var(--muted);padding:12px 10px;font-size:14px}nav button span{font-size:19px;width:21px;text-align:center}nav button.active{color:var(--accent);background:var(--surface2);border-color:var(--line)}nav b{margin-left:auto;font-size:12px}.aside-bottom{margin-top:auto;display:flex;align-items:center;gap:8px;color:var(--muted);font-size:13px;padding:8px}.dot{width:9px;height:9px;border-radius:50%;background:var(--accent)}main{padding:26px 32px;min-width:0;max-width:1700px;width:100%;margin:0 auto}header{display:flex;align-items:center;justify-content:space-between;gap:15px;margin-bottom:24px}h1,h2,h3,p{margin:0 0 12px}h1{font-size:29px;margin-bottom:0}h2{font-size:19px}h3{font-size:16px;margin-top:16px}.muted{color:var(--muted)}.hero{border:1px solid #287768;background:linear-gradient(115deg,#123e40,#162b45);color:#efffff;padding:26px;border-radius:16px;display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:20px}.hero h2{font-size:26px}.hero p{color:#b7d3d6;max-width:650px}.eyebrow{font-size:11px;font-weight:700;letter-spacing:.16em}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:18px}.card{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:20px;box-shadow:var(--shadow);min-width:0;margin-bottom:16px}.metric p{font-size:13px;color:var(--muted)}.metric strong{font-size:32px}.metrics .card{margin:0}.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.review-grid{display:grid;grid-template-columns:minmax(240px,1fr) minmax(0,1.7fr);gap:16px;align-items:start}.toolbar,.tools,.settings-inline{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.toolbar{margin-bottom:16px}.toolbar input{flex:1;min-width:120px}.joblist{display:grid;gap:7px}.jobrow{display:flex;gap:10px;align-items:center;text-align:left;width:100%;padding:10px;background:var(--surface2);border-color:transparent;min-width:0}.job-icon{background:var(--bg);border-radius:8px;width:35px;height:35px;display:grid;place-items:center;color:var(--accent);flex:none}.jobinfo{flex:1;min-width:0}.jobinfo strong{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px}.bar{height:7px;background:var(--line);border-radius:12px;overflow:hidden;margin:8px 0}.bar i{display:block;height:100%;background:var(--accent);border-radius:12px;transition:width .4s}.badge{background:var(--bg);border:1px solid var(--line);border-radius:20px;padding:4px 9px;font-size:11px;color:var(--muted);white-space:normal;max-width:130px;text-align:center}.badge.good{color:var(--accent);border-color:var(--accent)}.badge.bad{color:var(--danger)}.line{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.line:last-child{border-bottom:none}.line h2{margin:0}.event{align-items:flex-start}.event strong{font-size:13px}.empty{padding:26px;text-align:center;color:var(--muted)}form{display:grid;gap:14px}label{display:grid;gap:6px;font-size:14px;font-weight:600}input,textarea,select{max-width:100%;min-width:0}textarea{resize:vertical;min-height:78px;line-height:1.5}details{padding:12px 0}details label{margin:12px 0}summary{cursor:pointer;color:var(--accent);font-weight:600}.form{max-width:900px}.check{display:flex;align-items:center;gap:9px;font-weight:400;margin:10px 0}.check input{accent-color:var(--accent);width:19px;height:19px;flex:none}.progress{display:flex;align-items:center;gap:10px}.progress .bar{flex:1}.review video{width:100%;max-height:520px;background:#03070c;border-radius:12px;margin:12px 0}.review .tools{margin:12px 0}.review form{margin-top:14px}.exportgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.button{text-decoration:none;text-align:center}.chosen{border-color:var(--accent);color:var(--accent)}.danger{color:var(--danger);margin:14px 0}.alert,.notice{border:1px solid var(--danger);color:var(--danger);border-radius:9px;padding:12px;margin:10px 0;overflow-wrap:anywhere;display:flex;justify-content:space-between;align-items:center;gap:8px}.notice{border-color:var(--accent);color:var(--accent)}.alert button,.notice button{padding:2px 8px}.spinner{width:19px;height:19px;border:2px solid var(--line);border-top-color:var(--accent);border-radius:50%;display:inline-block;animation:spin .7s linear infinite;flex:none}@keyframes spin{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){*{animation-duration:.01ms!important;transition:none!important}}.login,.center{min-height:100vh;display:grid;place-content:center;padding:20px;background:radial-gradient(ellipse at top,#1a545248,transparent 60%),var(--bg)}.logincard{width:min(420px,calc(100vw - 40px));padding:30px;background:var(--surface);border:1px solid var(--line);border-radius:20px;box-shadow:var(--shadow)}.logincard .logo{margin-bottom:20px}.logincard h1{font-size:24px;margin-bottom:10px}.logincard .settings-inline{margin-top:16px}.center{justify-items:center;gap:16px}footer{color:var(--muted);font-size:12px;margin-top:24px}.prose{max-width:800px}.prose li{margin:12px 0}.prose code{background:var(--surface2);padding:3px;overflow-wrap:anywhere}@media(max-width:1050px){.shell{grid-template-columns:190px minmax(0,1fr)}main{padding:20px}.review-grid,.two{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(2,1fr)}}@media(max-width:680px){.shell{display:block}aside{position:static;height:auto;padding:12px;border-right:0;border-bottom:1px solid var(--line);gap:12px}.brand{padding:0}.brand .logo{width:34px;height:34px;font-size:18px}nav{display:flex;overflow-x:auto;gap:4px}nav button{white-space:nowrap;padding:7px 9px;font-size:12px}nav button span{font-size:15px}.aside-bottom{display:none}main{padding:14px}header{align-items:flex-start;flex-wrap:wrap}h1{font-size:23px}.hero{padding:18px;flex-direction:column;align-items:flex-start}.hero h2{font-size:21px}.metrics{gap:8px}.card{padding:14px}.metric strong{font-size:24px}.job-icon{display:none}.jobrow{gap:7px}.jobrow .badge{max-width:95px}.review-grid{display:block}.tools select,.tools button{padding:8px}.exportgrid{grid-template-columns:1fr 1fr}}
.reviewgrid{display:grid;grid-template-columns:minmax(220px,1fr) minmax(0,1.7fr);gap:16px;align-items:start}.reviewgrid video{width:100%;max-height:500px;background:#03070c;border-radius:10px}.reviewgrid .button{display:inline-block}.login-card{width:min(420px,calc(100vw - 40px));padding:28px}.pre{white-space:pre-wrap}.floating{position:fixed;bottom:18px;right:18px;background:var(--surface2);color:var(--accent);padding:12px;border:1px solid var(--accent);border-radius:10px;z-index:10}.reviewgrid .tools{margin:12px 0}@media(max-width:1050px){.reviewgrid{grid-template-columns:1fr}}
"#;
type Shared = Rc<RefCell<State>>;
#[derive(Default)]
struct State {
    user: bool,
    page: String,
    selected: String,
    jobs: Vec<Value>,
    system: Value,
    job: Value,
    error: String,
    notice: String,
    loading: bool,
    lang: String,
    theme: String,
    monitor: Value,
    guides: Value,
    logs: Vec<Value>,
    logs_error: bool,
    offset: u64,
}
fn doc() -> Document {
    web_sys::window().unwrap().document().unwrap()
}
fn el(tag: &str, class: &str, text: &str) -> Element {
    let e = doc().create_element(tag).unwrap();
    if !class.is_empty() {
        e.set_class_name(class);
    }
    if !text.is_empty() {
        e.set_text_content(Some(text));
    }
    e
}
fn add(parent: &Element, child: &Element) {
    parent.append_child(child).unwrap();
}
fn node(parent: &Element, tag: &str, class: &str, text: &str) -> Element {
    let e = el(tag, class, text);
    add(parent, &e);
    e
}
fn attr(e: &Element, k: &str, v: &str) {
    e.set_attribute(k, v).unwrap();
}
fn button(parent: &Element, text: &str, act: &str, id: &str, class: &str) -> Element {
    let b = node(parent, "button", class, text);
    attr(&b, "type", "button");
    attr(&b, "data-action", act);
    attr(&b, "data-id", id);
    b
}
fn text(v: &Value, k: &str) -> String {
    v.get(k).and_then(Value::as_str).unwrap_or("").to_string()
}
fn arr(v: &Value, k: &str) -> Vec<Value> {
    v.get(k)
        .and_then(Value::as_array)
        .cloned()
        .unwrap_or_default()
}
fn num(v: &Value, k: &str) -> u64 {
    v.get(k).and_then(Value::as_u64).unwrap_or(0)
}
fn tr<'a>(s: &State, id: &'a str, en: &'a str) -> &'a str {
    if s.lang == "en" {
        en
    } else {
        id
    }
}
fn time(v: u64) -> String {
    if v == 0 {
        "—".into()
    } else {
        js_sys::Date::new(&JsValue::from_f64(v as f64 * 1000.))
            .to_locale_string("en-GB", &JsValue::UNDEFINED)
            .into()
    }
}
fn input(p: &Element, id: &str, label: &str, kind: &str, value: &str, required: bool) -> Element {
    let l = node(p, "label", "", label);
    attr(&l, "for", id);
    let e = node(
        &l,
        if kind == "textarea" {
            "textarea"
        } else {
            "input"
        },
        "",
        "",
    );
    attr(&e, "id", id);
    if kind == "textarea" {
        attr(&e, "rows", "4");
        e.clone()
            .dyn_into::<HtmlTextAreaElement>()
            .unwrap()
            .set_value(value);
    } else {
        attr(&e, "type", kind);
        e.clone()
            .dyn_into::<HtmlInputElement>()
            .unwrap()
            .set_value(value);
    }
    if required {
        attr(&e, "required", "");
    }
    e
}
fn select(p: &Element, id: &str, label: &str, options: &[(&str, &str)], default: &str) -> Element {
    let l = node(p, "label", "", label);
    attr(&l, "for", id);
    let e = node(&l, "select", "", "");
    attr(&e, "id", id);
    for (v, t) in options {
        let op = node(&e, "option", "", t);
        attr(&op, "value", v);
    }
    e.clone()
        .dyn_into::<HtmlSelectElement>()
        .unwrap()
        .set_value(default);
    e
}
fn val(id: &str) -> String {
    let Some(e) = doc().get_element_by_id(id) else {
        return String::new();
    };
    if let Some(x) = e.dyn_ref::<HtmlInputElement>() {
        return x.value();
    }
    if let Some(x) = e.dyn_ref::<HtmlTextAreaElement>() {
        return x.value();
    }
    if let Some(x) = e.dyn_ref::<HtmlSelectElement>() {
        return x.value();
    }
    String::new()
}
fn checked(id: &str) -> bool {
    doc()
        .get_element_by_id(id)
        .and_then(|e| e.dyn_into::<HtmlInputElement>().ok())
        .is_some_and(|e| e.checked())
}
fn lines(v: &str) -> Vec<String> {
    v.lines()
        .map(str::trim)
        .filter(|x| !x.is_empty())
        .map(str::to_string)
        .collect()
}
fn form(parent: &Element, id: &str) -> Element {
    let f = node(parent, "form", "form", "");
    attr(&f, "id", id);
    f
}
fn submit(f: &Element, label: &str) {
    let b = node(f, "button", "primary", label);
    attr(&b, "type", "submit")
}
fn link(p: &Element, label: &str, href: &str, class: &str) {
    let a = node(p, "a", class, label);
    attr(&a, "href", href);
}
fn safe_link(p: &Element, label: &str, href: &str) {
    if href.starts_with("https://") || href.starts_with("http://") {
        let a = node(p, "a", "", label);
        attr(&a, "href", href);
        attr(&a, "target", "_blank");
        attr(&a, "rel", "noopener noreferrer");
    }
}
fn load_pref(k: &str, default: &str) -> String {
    web_sys::window()
        .unwrap()
        .local_storage()
        .ok()
        .flatten()
        .and_then(|s| s.get_item(k).ok().flatten())
        .unwrap_or(default.into())
}
fn pref(k: &str, v: &str) {
    if let Ok(Some(s)) = web_sys::window().unwrap().local_storage() {
        let _ = s.set_item(k, v);
    }
}
fn progress(p: &Element, n: u64) {
    let wrap = node(p, "div", "progress", "");
    let b = node(&wrap, "div", "bar", "");
    let i = node(&b, "i", "", "");
    attr(&i, "style", &format!("width:{}%", n.min(100)));
    node(&wrap, "b", "", &format!("{}%", n.min(100)));
}
fn state_badge(p: &Element, s: &str) {
    node(
        p,
        "span",
        if ["APPROVED","AVAILABLE","REACHABLE","ONLINE"].contains(&s) {
            "badge good"
        } else if ["FAILED", "RECOVERY_REQUIRED","ERROR","NOT_AVAILABLE","AUTH_REQUIRED","STALE"].contains(&s) {
            "badge bad"
        } else {
            "badge"
        },
        &s.replace('_', " ").to_lowercase(),
    );
}
fn jobs_list(p: &Element, jobs: &[Value]) {
    if jobs.is_empty() {
        node(p, "p", "empty", "Belum ada proyek / No projects");
        return;
    }
    for j in jobs {
        let b = button(p, "", "open", &text(j, "id"), "jobrow");
        let content = node(&b, "div", "jobinfo", "");
        node(&content, "strong", "", &text(j, "title"));
        node(&content, "small", "", &time(num(j, "created")));
        progress(&content, num(j, "progress"));
        state_badge(&b, &text(j, "state"));
    }
}
fn events(p: &Element, rows: &[Value]) {
    for r in rows {
        let l = node(p, "div", "line", "");
        let left = node(&l, "div", "", "");
        node(&left, "strong", "", &text(r, "kind"));
        node(&left, "small", "", &text(r, "detail"));
        node(&l, "small", "", &time(num(r, "created")));
    }
    if rows.is_empty() {
        node(p, "p", "muted", "No events");
    }
}
fn new_project(p: &Element, s: &State) {
    let card = node(p, "section", "card", "");
    node(&card, "h2", "", tr(s, "Brief produksi", "Production brief"));
    let f = form(&card, "create");
    let title = input(
        &f,
        "title",
        tr(s, "Judul proyek", "Project title"),
        "text",
        "",
        true,
    );
    attr(&title, "minlength", "3");
    attr(&title, "maxlength", "100");
    let brief = input(&f, "brief", "Brief", "textarea", "", true);
    attr(&brief, "minlength", "3");
    attr(&brief, "maxlength", "4000");
    let row = node(&f, "div", "two", "");
    select(
        &row,
        "language",
        tr(s, "Bahasa naskah", "Script language"),
        &[("id", "Indonesia"), ("en", "English")],
        &s.lang,
    );
    let mut ops = vec![("template", "Offline template")];
    if text(s.system.get("ai").unwrap_or(&Value::Null), "mode") == "local_ai" {
        ops.push(("local_ai", "Local Ollama AI"));
    }
    select(&row, "mode", "Draft mode", &ops, "template");
    input(
        &f,
        "sources",
        tr(
            s,
            "Sumber: judul | URL (satu per baris)",
            "Sources: title | URL (one per line)",
        ),
        "textarea",
        "",
        false,
    );
    input(
        &f,
        "own-script",
        tr(
            s,
            "Naskah sendiri (satu scene per baris)",
            "Own script (one scene per line)",
        ),
        "textarea",
        "",
        false,
    );
    let det = node(&f, "details", "", "");
    node(
        &det,
        "summary",
        "",
        tr(s, "Lima prompt Markdown", "Five Markdown prompts"),
    );
    for key in ["brief", "script", "visual", "production", "publishing"] {
        let e = input(&det, &format!("prompt-{key}"), key, "textarea", "", false);
        attr(&e, "maxlength", "6000");
    }
    submit(&f, tr(s, "Buat draft", "Create draft"));
}
fn review(p: &Element, s: &State) {
    let row = node(p, "div", "reviewgrid", "");
    let list = node(&row, "section", "card", "");
    node(&list, "h2", "", tr(s, "Pilih proyek", "Select project"));
    jobs_list(&list, &s.jobs);
    let card = node(&row, "section", "card", "");
    if s.job.is_null() {
        node(
            &card,
            "p",
            "empty",
            tr(
                s,
                "Pilih proyek untuk review.",
                "Select a project for review.",
            ),
        );
        return;
    }
    let j = &s.job;
    let st = text(j, "state");
    let id = text(j, "id");
    let prefix = format!("/api/jobs/{id}");
    let h = node(&card, "div", "line", "");
    node(&h, "h2", "", &text(j, "title"));
    state_badge(&h, &st);
    progress(&card, num(j, "progress"));
    if ACTIVE.contains(&st.as_str()) {
        node(&card, "span", "spinner", "");
    }
    node(&card, "p", "muted", &text(j, "brief"));
    if let Some(err) = j["error"].as_str() {
        node(&card, "p", "alert", err);
    }
    node(&card, "h3", "", tr(s, "Sumber", "Sources"));
    for r in arr(j, "sources") {
        safe_link(&card, &text(&r, "title"), &text(&r, "url"));
        node(&card, "br", "", "");
    }
    let script = arr(j, "script")
        .iter()
        .filter_map(Value::as_str)
        .collect::<Vec<_>>()
        .join("\n");
    if st == "SCRIPT_REVIEW" {
        let f = form(&card, "script");
        let area = input(
            &f,
            "script-editor",
            tr(
                s,
                "Naskah: satu scene per baris",
                "Script: one scene per line",
            ),
            "textarea",
            &script,
            true,
        );
        attr(&area, "rows", "10");
        submit(&f, tr(s, "Simpan naskah", "Save script"));
        button(
            &f,
            tr(s, "Simpan & setujui render", "Save & approve render"),
            "render",
            "",
            "primary",
        );
    } else {
        let d = node(&card, "details", "", "");
        node(&d, "summary", "", tr(s, "Naskah", "Script"));
        node(&d, "p", "pre", &script);
    }
    if j["artifact"].is_string() {
        node(&card, "h3", "", "Preview video");
        for orient in ["landscape", "vertical"] {
            let d = node(&card, "details", "", "");
            node(&d, "summary", "", orient);
            if orient == "landscape" {
                attr(&d, "open", "");
            }
            let v = node(&d, "video", "", "");
            attr(&v, "controls", "");
            attr(&v, "preload", "metadata");
            attr(&v, "src", &format!("{prefix}/files/{orient}.mp4"));
        }
        let tools = node(&card, "div", "tools", "");
        for (n, l) in [
            ("subtitles.srt", "Subtitle SRT"),
            ("quality.json", "QC JSON"),
            ("script.txt", "Script"),
        ] {
            link(&tools, l, &format!("{prefix}/files/{n}"), "button");
        }
    }
    if st == "VIDEO_REVIEW" {
        node(
            &card,
            "h3",
            "",
            tr(s, "Persetujuan editorial", "Editorial approval"),
        );
        let f = form(&card, "approval");
        for (i, label) in [
            tr(s, "Naskah dan fakta diperiksa", "Script and facts verified"),
            tr(
                s,
                "Hak penggunaan media dan suara diperiksa",
                "Media and voice rights verified",
            ),
            tr(
                s,
                "Video, audio dan subtitle diperiksa",
                "Video, audio and subtitles verified",
            ),
            tr(
                s,
                "Ketentuan platform diperiksa",
                "Platform requirements verified",
            ),
        ]
        .iter()
        .enumerate()
        {
            let l = node(&f, "label", "check", "");
            let c = node(&l, "input", "", "");
            attr(&c, "type", "checkbox");
            attr(&c, "id", &format!("check-{i}"));
            attr(&c, "required", "");
            node(&l, "span", "", label);
        }
        input(
            &f,
            "schedule",
            tr(s, "Jadwal ekspor (opsional)", "Export schedule (optional)"),
            "datetime-local",
            "",
            false,
        );
        submit(&f, tr(s, "Setujui video", "Approve video"));
        button(
            &card,
            tr(s, "Revisi naskah", "Revise script"),
            "revise",
            "",
            "",
        );
    }
    if st == "APPROVED" {
        node(
            &card,
            "h3",
            "",
            tr(s, "Paket publikasi manual", "Manual publishing packages"),
        );
        node(
            &card,
            "p",
            "muted",
            &format!("Schedule: {}", time(num(j, "scheduled"))),
        );
        if num(j, "scheduled") as f64 <= js_sys::Date::now() / 1000.0 {
            let g = node(&card, "div", "exportgrid", "");
            for p in PLATFORMS {
                link(
                    &g,
                    &format!("{p} ↓"),
                    &format!("{prefix}/export/{p}"),
                    "button",
                );
            }
            link(
                &g,
                "YouTube Shorts ↓",
                &format!("{prefix}/export/youtube?variant=vertical"),
                "button",
            );
            let f = form(&card, "publication");
            let options: Vec<_> = PLATFORMS.iter().map(|&x| (x, x)).collect();
            select(&f, "platform", "Platform", &options, "youtube");
            input(
                &f,
                "reference",
                tr(
                    s,
                    "ID / URL publikasi yang benar-benar sudah diunggah",
                    "Actual published post ID / URL",
                ),
                "text",
                "",
                true,
            );
            submit(
                &f,
                tr(s, "Catat publikasi manual", "Record manual publication"),
            );
        }
        for r in arr(j, "publications") {
            let l = node(&card, "div", "line", "");
            node(&l, "span", "", &text(&r, "platform"));
            node(
                &l,
                "span",
                "",
                &format!("{}: {}", text(&r, "state"), text(&r, "reference")),
            );
        }
    }
    let tools = node(&card, "div", "tools", "");
    if [
        "DRAFT_QUEUED",
        "DRAFTING",
        "SCRIPT_REVIEW",
        "RENDER_QUEUED",
        "RENDERING",
        "VIDEO_REVIEW",
    ]
    .contains(&st.as_str())
    {
        button(&tools, tr(s, "Batalkan", "Cancel"), "cancel", "", "danger");
    }
    if ["FAILED", "RECOVERY_REQUIRED", "CANCELLED"].contains(&st.as_str()) {
        button(&tools, tr(s, "Coba lagi", "Retry"), "retry", "", "");
    }
    node(&card, "h3", "", "Activity");
    events(&card, &arr(j, "events"));
}
fn render(s: &State) {
    let root = doc().get_element_by_id("root").unwrap();
    root.set_text_content(None);
    if let Some(html) = doc().document_element() {
        attr(&html, "data-theme", &s.theme);
        attr(&html, "lang", &s.lang);
    }
    if !s.user {
        let wrap = node(&root, "div", "login", "");
        let card = node(&wrap, "section", "card login-card", "");
        node(&card, "div", "logo", "T");
        node(&card, "h1", "", "TenRusl Content Factory");
        node(&card, "p", "muted", "Rust WebAssembly • self-hosted");
        if !s.error.is_empty() {
            node(&card, "p", "alert", &s.error);
        }
        if s.loading {
            node(&card, "p", "muted", "Memuat…");
            return;
        }
        let f = form(&card, "login");
        input(&f, "username", "Username", "text", "admin", true);
        input(&f, "password", "Password", "password", "", true);
        submit(&f, tr(s, "Masuk", "Sign in"));
        return;
    }
    let shell = node(&root, "div", "shell", "");
    let side = node(&shell, "aside", "", "");
    let brand = node(&side, "div", "brand", "");
    node(&brand, "div", "logo", "T");
    let b = node(&brand, "div", "", "");
    node(&b, "strong", "", "TenRusl");
    node(&b, "small", "", "AI Content Factory");
    let nav = node(&side, "nav", "", "");
    let names = [
        ("overview", tr(s, "Ringkasan", "Overview")),
        ("create", tr(s, "Proyek baru", "New project")),
        ("jobs", tr(s, "Antrean proyek", "Project queue")),
        ("review", tr(s, "Pusat review", "Review center")),
        ("publish", tr(s, "Publikasi", "Publishing")),
        ("system", tr(s, "Sistem & worker", "System & workers")),
        ("logs", tr(s, "Log aktivitas", "Activity log")),
        ("help", tr(s, "Panduan instalasi", "Installation guide")),
        ("services", tr(s, "Integrasi & monitoring", "Integrations & monitoring")),
    ];
    for (id, label) in names {
        button(
            &nav,
            label,
            "page",
            id,
            if s.page == id { "active" } else { "" },
        );
    }
    link(&nav, tr(s, "Control Center · Instalasi", "Control Center · Install"), "/api/control/ui", "button");
    let online = arr(&s.system, "workers")
        .iter()
        .filter(|w| w["online"].as_bool() == Some(true))
        .count();
    node(
        &side,
        "div",
        "aside-bottom",
        &format!("{online} worker online"),
    );
    let main = node(&shell, "main", "", "");
    let header = node(&main, "header", "", "");
    let heading = node(&header, "div", "", "");
    node(&heading, "small", "", "TENRUSL / RUST CONTROL PANEL");
    node(
        &heading,
        "h1",
        "",
        names
            .iter()
            .find(|(k, _)| *k == s.page)
            .map(|(_, v)| *v)
            .unwrap_or("Overview"),
    );
    let tools = node(&header, "div", "tools", "");
    button(&tools, &s.lang.to_uppercase(), "language", "", "");
    button(&tools, &format!("Theme: {}", s.theme), "theme", "", "");
    button(&tools, tr(s, "Refresh", "Refresh"), "refresh", "", "");
    button(&tools, tr(s, "Keluar", "Sign out"), "logout", "", "");
    if !s.error.is_empty() {
        node(&main, "p", "alert", &s.error);
    }
    if !s.notice.is_empty() {
        node(&main, "p", "notice", &s.notice);
    }
    if s.loading {
        node(&main, "p", "muted", "● Processing…");
    }
    match s.page.as_str() {
        "create" => new_project(&main, s),
        "review" => review(&main, s),
        "jobs" => {
            let c = node(&main, "section", "card", "");
            jobs_list(&c, &s.jobs);
            let tools=node(&c,"div","tools","");
            button(&tools,"Previous","prev","","");
            node(&tools,"span","",&format!("Offset: {}",s.offset));
            button(&tools,"Next","next","","");
        }
        "publish" => {
            let c = node(&main, "section", "card", "");
            node(
                &c,
                "h2",
                "",
                tr(
                    s,
                    "Ekspor dan catatan publikasi",
                    "Export and publication records",
                ),
            );
            node(
                &c,
                "p",
                "muted",
                tr(
                    s,
                    "Ekspor tidak mengunggah otomatis. Pilih proyek yang sudah disetujui.",
                    "Export does not publish automatically. Select an approved project.",
                ),
            );
            jobs_list(
                &c,
                &s.jobs
                    .iter()
                    .filter(|j| text(j, "state") == "APPROVED")
                    .cloned()
                    .collect::<Vec<_>>(),
            );
        }
        "logs" => {
            let c = node(&main, "section", "card", "");
            button(&c,"All logs","log_all","","");
            button(&c,"Error logs","log_errors","","");
            events(&c, &s.logs);
        }
        "system" => {
            let c = node(&main, "section", "card", "");
            node(&c, "h2", "", "Database & storage");
            node(&c, "p", "", &text(&s.system, "database"));
            let d = &s.system["disk"];
            let total = num(d, "total");
            let used = num(d, "used");
            node(
                &c,
                "p",
                "",
                &format!(
                    "{:.1} / {:.1} GiB",
                    used as f64 / 1073741824.,
                    total as f64 / 1073741824.
                ),
            );
            progress(&c, if total > 0 { used * 100 / total } else { 0 });
            node(
                &c,
                "p",
                "muted",
                "AI: offline/local only • publishing: manual export • service controls: CLI",
            );
            let c = node(&main, "section", "card", "");
            node(&c, "h2", "", "Workers");
            for w in arr(&s.system, "workers") {
                let l = node(&c, "div", "line", "");
                node(&l, "span", "", &text(&w, "id"));
                state_badge(
                    &l,
                    if w["online"] == true {
                        "ONLINE"
                    } else {
                        "OFFLINE"
                    },
                );
                node(&l, "small", "", &time(num(&w, "updated")));
                let m = &w["metrics"];
                let cpu = m["cpu_percent_of_quota"]
                    .as_f64()
                    .map(|v| format!("{v:.1}% quota"))
                    .unwrap_or_else(|| "N/A".into());
                let mem = m["memory_bytes"]
                    .as_u64()
                    .map(|v| format!("{:.1} MiB", v as f64 / 1048576.))
                    .unwrap_or_else(|| "N/A".into());
                let limit = m["memory_limit_bytes"]
                    .as_u64()
                    .map(|v| format!(" / {:.1} MiB", v as f64 / 1048576.))
                    .unwrap_or_default();
                node(
                    &c,
                    "small",
                    "",
                    &format!("Worker cgroup • CPU {cpu} • RAM {mem}{limit}"),
                );
            }
        }
        "help" => control::guides(&main,s),
        "services" => control::services(&main,s),
        _ => {
            let hero = node(&main, "section", "hero", "");
            let a = node(&hero, "div", "", "");
            node(
                &a,
                "h2",
                "",
                tr(
                    s,
                    "Dari ide menjadi video siap review.",
                    "From idea to review-ready video.",
                ),
            );
            node(
                &a,
                "p",
                "",
                tr(
                    s,
                    "Naskah, rendering, persetujuan dan ekspor dalam satu workspace.",
                    "Scripts, rendering, approval and export in one workspace.",
                ),
            );
            button(
                &hero,
                tr(s, "＋ Buat proyek", "＋ Create project"),
                "page",
                "create",
                "primary",
            );
            let metrics = node(&main, "div", "metrics", "");
            let counts=&s.system["counts"];
            let queue=ACTIVE.iter().map(|k|num(counts,k) as usize).sum::<usize>();
            let reviews=(num(counts,"SCRIPT_REVIEW")+num(counts,"VIDEO_REVIEW")) as usize;
            let approved=num(counts,"APPROVED") as usize;
            for (label, n) in [
                (tr(s, "Antrean aktif", "Active queue"), queue),
                (tr(s, "Menunggu review", "Awaiting review"), reviews),
                (tr(s, "Disetujui", "Approved"), approved),
                (
                    tr(s, "Publikasi tercatat", "Recorded posts"),
                    num(&s.system, "publications") as usize,
                ),
            ] {
                let c = node(&metrics, "div", "card metric", "");
                node(&c, "p", "muted", label);
                node(&c, "strong", "", &n.to_string());
            }
            let c = node(&main, "section", "card", "");
            node(&c, "h2", "", tr(s, "Proses terbaru", "Recent jobs"));
            jobs_list(&c, &s.jobs.iter().take(8).cloned().collect::<Vec<_>>());
        }
    }
    node(
        &main,
        "footer",
        "",
        "TenRusl AI Content Factory • Rust WASM v1.2.0 RC.2",
    );
}
async fn api(path: &str, method: &str, body: Option<Value>) -> Result<Value, String> {
    let opts = RequestInit::new();
    opts.set_method(method);
    if let Some(v) = body.as_ref() {
        opts.set_body(&JsValue::from_str(&v.to_string()));
    }
    let req = Request::new_with_str_and_init(path, &opts)
        .map_err(|_| "Request initialization failed".to_string())?;
    req.headers()
        .set("X-Factory-Request", "1")
        .map_err(|_| "Header error".to_string())?;
    if body.is_some() {
        req.headers()
            .set("Content-Type", "application/json")
            .map_err(|_| "Header error".to_string())?;
    }
    let response = JsFuture::from(web_sys::window().unwrap().fetch_with_request(&req))
        .await
        .map_err(|_| "Network/API unavailable".to_string())?
        .dyn_into::<Response>()
        .map_err(|_| "Invalid response".to_string())?;
    let code = response.status();
    let raw = JsFuture::from(response.text().map_err(|_| "Response error".to_string())?)
        .await
        .map_err(|_| "Response error".to_string())?
        .as_string()
        .unwrap_or_default();
    let v: Value = serde_json::from_str(&raw).unwrap_or(Value::Null);
    if code == 401 {
        return Err("AUTH_REQUIRED".into());
    }
    if !response.ok() {
        return Err(v
            .get("detail")
            .map(|x| {
                x.as_str()
                    .map(str::to_string)
                    .unwrap_or_else(|| x.to_string())
            })
            .unwrap_or_else(|| format!("HTTP {code}")));
    }
    Ok(v)
}
async fn refresh(state: Shared) -> Result<(), String> {
    let (offset,page,errors)={let s=state.borrow();(s.offset,s.page.clone(),s.logs_error)};
    let a = api(&format!("/api/jobs?limit=50&offset={offset}"), "GET", None).await?;
    let b = api("/api/system", "GET", None).await?;
    let selected = state.borrow().selected.clone();
    let j = if selected.is_empty() {
        Value::Null
    } else {
        api(&format!("/api/jobs/{selected}"), "GET", None).await?
    };
    let monitor=if page=="services"||page=="help"{api("/api/monitor","GET",None).await?}else{Value::Null};
    let guides=if page=="help"{api("/api/guides","GET",None).await?}else{Value::Null};
    let logs=if page=="logs"{api(&format!("/api/logs?level={}",if errors{"error"}else{"all"}),"GET",None).await?}else{Value::Null};
    let mut s = state.borrow_mut();
    if !monitor.is_null(){s.monitor=monitor;}
    if !guides.is_null(){s.guides=guides;}
    if let Some(a)=logs.as_array(){s.logs=a.clone();}
    s.jobs = a.as_array().cloned().unwrap_or_default();
    s.system = b;
    s.job = j;
    Ok(())
}
fn complete(state: &Shared, result: Result<(), String>) {
    let mut s = state.borrow_mut();
    s.loading = false;
    match result {
        Ok(()) => s.error.clear(),
        Err(e) => {
            if e == "AUTH_REQUIRED" {
                s.user = false;
                s.error = "Login diperlukan / Login required".into();
            } else {
                s.error = e;
                if let Some(p)=doc().query_selector(".floating").ok().flatten(){p.set_text_content(Some(&s.error));}
                if matches!(s.page.as_str(),"create") || (s.page=="review" && !s.job.is_null()) {return;}
            }
        }
    }
    render(&s);
}
fn perform(state: Shared, act: String, body: Option<Value>) {
    if state.borrow().loading {
        return;
    }
    {
        let mut s = state.borrow_mut();
        s.loading = true;
        s.error.clear();
        s.notice.clear();
    }
    // Preserve form values until completion; show only a transient status.
    if let Some(root) = doc().get_element_by_id("root") {
        let p = node(&root, "div", "floating", "Processing…");
        attr(&p, "role", "status");
    }
    spawn_local(async move {
        let result = async {
            let selected = state.borrow().selected.clone();
            match act.as_str() {
                "login" => match api("/api/login", "POST", body).await {
                    Ok(_) => {
                        state.borrow_mut().user = true;
                    }
                    Err(e) => {
                        return Err(if e == "AUTH_REQUIRED" {
                            "Kredensial tidak valid / Invalid credentials".into()
                        } else {
                            e
                        })
                    }
                },
                "logout" => {
                    api("/api/logout", "POST", None).await?;
                    let mut s = state.borrow_mut();
                    s.user = false;
                    s.job = Value::Null;
                    s.selected.clear();
                    return Ok(());
                }
                "create" => {
                    let j = api("/api/jobs", "POST", body).await?;
                    let mut s = state.borrow_mut();
                    s.selected = text(&j, "id");
                    s.job = j;
                    s.page = "review".into();
                }
                "render" => {
                    api(&format!("/api/jobs/{selected}/script"), "PUT", body).await?;
                    api(&format!("/api/jobs/{selected}/render"), "POST", None).await?;
                }
                "script" => {
                    api(&format!("/api/jobs/{selected}/script"), "PUT", body).await?;
                }
                "refresh" | "open" => {}
                action => {
                    api(&format!("/api/jobs/{selected}/{action}"), "POST", body).await?;
                }
            }
            refresh(state.clone()).await?;
            Ok(())
        }
        .await;
        complete(&state, result);
    });
}
fn submit_form(state: Shared, id: &str) {
    let data = match id {
        "login" => json!({"username":val("username"),"password":val("password")}),
        "create" => {
            let mut sources = vec![];
            for line in lines(&val("sources")) {
                let Some((title, url)) = line.split_once('|') else {
                    state.borrow_mut().error = "Source format: title | https://url".into();
                    if let Some(f)=doc().get_element_by_id("create"){node(&f,"p","alert","Source format: title | https://url");}
                    return;
                };
                sources.push(json!({"title":title.trim(),"url":url.trim()}));
            }
            let prompts = serde_json::Map::from_iter(
                ["brief", "script", "visual", "production", "publishing"]
                    .map(|k| (k.to_string(), json!(val(&format!("prompt-{k}"))))),
            );
            json!({"title":val("title"),"brief":val("brief"),"language":val("language"),"mode":val("mode"),"script":lines(&val("own-script")),"sources":sources,"prompts":prompts})
        }
        "script" => json!({"script":lines(&val("script-editor"))}),
        "approval" => {
            if !(0..4).all(|i| checked(&format!("check-{i}"))) {
                return;
            }
            let date = val("schedule");
            let t = if date.is_empty() {
                Value::Null
            } else {
                json!((js_sys::Date::new(&JsValue::from_str(&date)).get_time() / 1000.) as u64)
            };
            json!({"confirm":true,"scheduled":t})
        }
        "publication" => {
            json!({"platform":val("platform"),"reference":val("reference"),"confirm":true})
        }
        _ => return,
    };
    perform(
        state,
        match id {
            "approval" => "approve",
            "publication" => "publications",
            v => v,
        }
        .into(),
        Some(data),
    );
}
#[wasm_bindgen(start)]
pub fn start() -> Result<(), JsValue> {
    let style = el("style", "", CSS);
    add(&doc().document_element().unwrap(), &style);
    let state = Rc::new(RefCell::new(State {
        page: "overview".into(),
        lang: load_pref("tenrusl-lang", "id"),
        theme: load_pref("tenrusl-theme", "system"),
        loading: true,
        ..Default::default()
    }));
    render(&state.borrow());
    let click_state = state.clone();
    let listener = Closure::<dyn FnMut(Event)>::new(move |event: Event| {
        let Some(target) = event.target().and_then(|x| x.dyn_into::<Element>().ok()) else {
            return;
        };
        let Some(b) = target.closest("[data-action]").ok().flatten() else {
            return;
        };
        if click_state.borrow().loading {
            return;
        }
        let action = b.get_attribute("data-action").unwrap_or_default();
        let id = b.get_attribute("data-id").unwrap_or_default();
        match action.as_str() {
            "page" => {
                let mut s = click_state.borrow_mut();
                s.page = id;
                s.error.clear();
                let refresh_page=matches!(s.page.as_str(),"services"|"help"|"logs"|"jobs");
                render(&s);
                drop(s);
                if refresh_page{perform(click_state.clone(),"refresh".into(),None);}
            }
            "language" => {
                let mut s = click_state.borrow_mut();
                s.lang = if s.lang == "id" { "en" } else { "id" }.into();
                pref("tenrusl-lang", &s.lang);
                render(&s);
            }
            "theme" => {
                let mut s = click_state.borrow_mut();
                s.theme = match s.theme.as_str() {
                    "system" => "dark",
                    "dark" => "light",
                    _ => "system",
                }
                .into();
                pref("tenrusl-theme", &s.theme);
                if let Some(html)=doc().document_element(){attr(&html,"data-theme",&s.theme);}
                b.set_text_content(Some(&format!("Theme: {}",s.theme)));
            }
            "prev" | "next" | "log_all" | "log_errors" => {
                {let mut s=click_state.borrow_mut(); match action.as_str(){ "prev"=>s.offset=s.offset.saturating_sub(50),"next"=>{if s.jobs.len()==50{s.offset+=50;}},"log_errors"=>s.logs_error=true,_=>s.logs_error=false}}
                perform(click_state.clone(),"refresh".into(),None);
            }
            "open" => {
                {
                    let mut s = click_state.borrow_mut();
                    s.selected = id;
                    s.job = Value::Null;
                    s.page = "review".into();
                }
                perform(click_state.clone(), "open".into(), None);
            }
            "render" => perform(
                click_state.clone(),
                action,
                Some(json!({"script":lines(&val("script-editor"))})),
            ),
            "cancel" => {
                if web_sys::window()
                    .unwrap()
                    .confirm_with_message("Cancel project / Batalkan proyek?")
                    .unwrap_or(false)
                {
                    perform(click_state.clone(), action, None);
                }
            }
            _ => perform(click_state.clone(), action, None),
        }
    });
    doc().add_event_listener_with_callback("click", listener.as_ref().unchecked_ref())?;
    listener.forget();
    let sub_state = state.clone();
    let listener = Closure::<dyn FnMut(Event)>::new(move |e: Event| {
        e.prevent_default();
        if sub_state.borrow().loading {
            return;
        }
        if let Some(f) = e.target().and_then(|x| x.dyn_into::<Element>().ok()) {
            submit_form(sub_state.clone(), &f.id());
        }
    });
    doc().add_event_listener_with_callback("submit", listener.as_ref().unchecked_ref())?;
    listener.forget();
    let poll = state.clone();
    let timer = Closure::<dyn FnMut()>::new(move || {
        let should = {
            let s = poll.borrow();
            s.user
                && !s.loading
                && (matches!(s.page.as_str(), "overview" | "jobs" | "logs" | "system" | "services")
                    || (s.page == "review" && ACTIVE.contains(&text(&s.job, "state").as_str())))
        };
        if should {
            poll.borrow_mut().loading = true;
            let st = poll.clone();
            spawn_local(async move {
                let r = refresh(st.clone()).await;
                complete(&st, r);
            });
        }
    });
    web_sys::window()
        .unwrap()
        .set_interval_with_callback_and_timeout_and_arguments_0(
            timer.as_ref().unchecked_ref(),
            4000,
        )?;
    timer.forget();
    spawn_local(async move {
        if api("/api/me", "GET", None).await.is_ok() {
            state.borrow_mut().user = true;
            let r = refresh(state.clone()).await;
            complete(&state, r);
        } else {
            state.borrow_mut().loading = false;
            render(&state.borrow());
        }
    });
    Ok(())
}
