FROM rust:1.100.1-bookworm AS build
ENV CARGO_BUILD_JOBS=2
WORKDIR /src
COPY apps/panel/Cargo.toml apps/panel/Cargo.lock ./
COPY apps/panel/ui ./ui
COPY apps/panel/server ./server
RUN rustup target add wasm32-unknown-unknown \
 && cargo install wasm-bindgen-cli --version 0.2.100 --locked \
 && cargo build --locked --release -p factory-panel-ui --target wasm32-unknown-unknown \
 && wasm-bindgen --target web --no-typescript --out-dir /dist target/wasm32-unknown-unknown/release/factory_panel_ui.wasm \
 && cargo build --locked --release -p factory-panel-server

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/* \
 && groupadd -g 10001 factory && useradd -u 10001 -g factory -M factory
COPY --from=build /src/target/release/factory-panel-server /usr/local/bin/factory-panel
COPY --from=build /dist /panel
ENV FACTORY_API=http://api:8000 FACTORY_PANEL_ASSETS=/panel PANEL_BIND=0.0.0.0:8080
USER 10001:10001
EXPOSE 8080
CMD ["factory-panel"]
