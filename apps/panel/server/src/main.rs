use axum::{
    body::{to_bytes, Body},
    extract::{Request, State},
    http::{header, HeaderValue, StatusCode},
    response::{IntoResponse, Response},
    routing::{any, get},
    Router,
};
use std::{path::PathBuf, time::Duration};

#[derive(Clone)]
struct App {
    client: reqwest::Client,
    backend: String,
    assets: PathBuf,
}

fn secure(mut response: Response) -> Response {
    let h = response.headers_mut();
    h.insert(
        header::X_CONTENT_TYPE_OPTIONS,
        HeaderValue::from_static("nosniff"),
    );
    h.insert(header::X_FRAME_OPTIONS, HeaderValue::from_static("DENY"));
    h.insert(
        header::REFERRER_POLICY,
        HeaderValue::from_static("no-referrer"),
    );
    h.insert(header::CONTENT_SECURITY_POLICY,HeaderValue::from_static("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; connect-src 'self'; media-src 'self' blob:; img-src 'self' data:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"));
    h.insert(header::CACHE_CONTROL, HeaderValue::from_static("no-store"));
    response
}
async fn shell() -> Response {
    // Browser-required bootstrap only; all UI is created by Rust WASM.
    secure(([(header::CONTENT_TYPE,"text/html; charset=utf-8")],
      "<!doctype html><html lang=\"id\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>TenRusl AI Content Factory</title><body><div id=\"root\">Memuat panel Rust…</div><script type=\"module\" src=\"/boot.js\"></script></body></html>").into_response())
}
async fn boot() -> Response {
    secure(([(header::CONTENT_TYPE,"text/javascript; charset=utf-8")],
      "import init from '/assets/factory_panel_ui.js'; init().catch(e=>{document.getElementById('root').textContent='Panel initialization failed: '+e;});").into_response())
}
async fn assets(State(state): State<App>, request: Request) -> Response {
    let (name, mime) = match request.uri().path() {
        "/assets/factory_panel_ui.js" => ("factory_panel_ui.js", "text/javascript; charset=utf-8"),
        "/assets/factory_panel_ui_bg.wasm" => ("factory_panel_ui_bg.wasm", "application/wasm"),
        _ => return StatusCode::NOT_FOUND.into_response(),
    };
    match tokio::fs::read(state.assets.join(name)).await {
        Ok(data) => secure(([(header::CONTENT_TYPE, mime)], data).into_response()),
        Err(_) => (
            StatusCode::SERVICE_UNAVAILABLE,
            "Build the Rust WASM panel first",
        )
            .into_response(),
    }
}
async fn proxy(State(state): State<App>, request: Request) -> Response {
    let (parts, body) = request.into_parts();
    let path = parts
        .uri
        .path_and_query()
        .map(|x| x.as_str())
        .unwrap_or("/");
    if !path.starts_with("/api/") && path != "/healthz" {
        return StatusCode::NOT_FOUND.into_response();
    }
    let Ok(bytes) = to_bytes(body, 150_000).await else {
        return (StatusCode::PAYLOAD_TOO_LARGE, "Request too large").into_response();
    };
    let mut req = state
        .client
        .request(parts.method, format!("{}{}", state.backend, path))
        .body(bytes);
    for key in [
        "cookie",
        "authorization",
        "content-type",
        "range",
        "if-range",
        "idempotency-key",
        "x-factory-request",
    ] {
        if let Some(v) = parts.headers.get(key) {
            req = req.header(key, v);
        }
    }
    let response = match req.send().await {
        Ok(r) => r,
        Err(_) => return (StatusCode::BAD_GATEWAY, "API service unavailable").into_response(),
    };
    let status = response.status();
    let headers = response.headers().clone();
    let mut output = Response::new(Body::from_stream(response.bytes_stream()));
    *output.status_mut() = status;
    for key in [
        "content-type",
        "content-length",
        "content-range",
        "accept-ranges",
        "content-disposition",
        "set-cookie",
        "etag",
        "last-modified",
    ] {
        for value in headers.get_all(key).iter() {
            output.headers_mut().append(key, value.clone());
        }
    }
    secure(output)
}
#[tokio::main]
async fn main() {
    let backend = std::env::var("FACTORY_API")
        .unwrap_or_else(|_| "http://127.0.0.1:8000".into())
        .trim_end_matches('/')
        .to_string();
    let asset_dir = PathBuf::from(
        std::env::var("FACTORY_PANEL_ASSETS").unwrap_or_else(|_| "apps/panel/dist".into()),
    );
    let client = reqwest::Client::builder()
        .connect_timeout(Duration::from_secs(5))
        .timeout(Duration::from_secs(900))
        .redirect(reqwest::redirect::Policy::none())
        .no_proxy()
        .build()
        .expect("HTTP client");
    let app = Router::new()
        .route("/", get(shell))
        .route("/boot.js", get(boot))
        .route("/assets/{name}", get(assets))
        .route("/healthz", get(proxy))
        .route("/api/{*path}", any(proxy))
        .with_state(App {
            client,
            backend,
            assets: asset_dir,
        });
    let addr = std::env::var("PANEL_BIND").unwrap_or_else(|_| "127.0.0.1:8080".into());
    let listener = tokio::net::TcpListener::bind(&addr)
        .await
        .expect("bind panel");
    println!("TenRusl Rust panel listening on {addr}");
    axum::serve(listener, app).await.expect("serve panel");
}
