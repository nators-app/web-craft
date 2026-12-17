# 순정 Rust 조립도구 구조

「순정」은 바깥 상자(crate) 없이 Rust 표준 라이브러리만 쓰고, 브라우저 쪽 스크립트도 쓰지 않는다는 뜻이다. 비유하면 부품을 사 오지 않고 공구함 기본 공구로만 짓는 집이다. 그래서 어느 컴퓨터에서나 `cargo` 하나로 똑같이 지어진다.

## 폴더

```
[#NN]_느낌 테마\
  조립도구\
    Cargo.toml          (dependencies 비어 있음)
    src\main.rs         서버를 열고 주소를 나눔
    src\state.rs        구성.txt 읽기 · 쓰기
    src\blocks.rs       블록마다 HTML 조각을 돌려줌
    src\page.rs         공통 CSS · 상단바 넷 · 꼬리말 · 페이지 조립
    구성.txt            지금 구성 (실행하며 생김)
  시안.html             내보낸 시안
  구성표.txt            내보낸 구성표
```

## 실행과 주소

- `cargo run --release` → `std::net::TcpListener` 로 `127.0.0.1:7878` 을 연다. 바깥에는 열지 않는다.
- `GET /` — 도구 화면 (왼쪽 도구 + 오른쪽 iframe 미리보기)
- `GET /preview?w=pc|tablet|phone` — 지금 구성으로 만든 페이지 (iframe 안)
- `GET /gallery` — 블록 모음 (모든 블록을 이름표와 함께)
- 바꾸는 일은 모두 `POST` (폼): `/set` (nav · accent) · `/add` (at · t) · `/move` (i · d) · `/del` (i) · `/cols` (i · n) · `/export`.
  - 폼마다 실행할 때 만든 표(토큰)를 숨겨 보내고, 서버는 표가 맞을 때만 받는다.
  - `Host` 가 `127.0.0.1:7878` · `localhost:7878` 이 아니면 거절, `Origin` 이 있으면 같은 주소일 때만.
  - 받은 값은 정해진 목록에서만: 블록 이름 · 단 수 2·3 · 정렬 넷 · 강조색(#과 6자리) · 번호는 범위 안.
  - 처리 뒤 `303 See Other` 로 `/` 로 돌려보낸다(새로고침해도 두 번 바뀌지 않게).
- `/export` 는 시안 폴더의 정해진 이름(`시안.html` · `구성표.txt`)에만 쓴다. 받은 값으로 파일 길을 만들지 않는다.
- 파일 길은 실행한 자리가 아니라 `env!("CARGO_MANIFEST_DIR")`(조립도구 폴더) 기준으로 만든다 — 다른 폴더에서 실행해도 엉뚱한 곳에 쓰지 않는다. (#02 에서 겪고 고침)
- `cargo run --release -- --export` 로 서버 없이 내보내기만 할 수 있게 한다.
- 실제로 지은 예: 98 폴더의 `[#02]_어둡고 따뜻한 세련 테마\조립도구\` (SHA-256 · base64 · 표 만들기도 표준 라이브러리로 `hash.rs` 에).
- 보안 점검은 web-security-craft 3번 표를 따른다.

## 구성.txt

```
nav split
accent D2461F
block hero
block cards 3
block shots
block alt
block start
```

## 블록 조각 (blocks.rs)

- `fn render(kind: &str, cols: u8) -> String` 하나로 모든 블록을 그린다.
- 블록 목록은 `const BLOCKS: &[(&str, &str, bool)]` = (기계 이름, 작가님이 읽는 이름, 2단/3단 고를 수 있나).
- 탭 블록(화면 보기 · 기기별 화면)은 스크립트 없이: 숨긴 라디오 단추 + `label` + `:checked ~` 선택자로 바뀐다.

## 페이지 (page.rs)

- 색 · 글꼴 · 간격은 제작사양서 값을 CSS 변수로 한곳에 둔다. 강조색만 `--accent` 로 구성에서 바뀐다.
- 상단바 넷은 같은 조각에 정렬 칸만 다르게: 좌우 나눔(메뉴 뒤에 빈 칸이 늘어남) · 가운데 모음(알약 하나, 위에 붙어 다님) · 왼쪽 모음 · 오른쪽 모음(로고 뒤에 빈 칸).
- 세 기기 (web-fix-craft 표와 같게):
  - `@media (max-width:1023px)` 태블릿: `.c3` 3단 → 2단, `.c3>:last-child:nth-child(odd){grid-column:1/-1}`, 글+그림 세로(글 먼저), 큰 제목 56px, 언어 단추 숨김.
  - `@media (max-width:760px)` 폰: 모든 단 1단, 메뉴 글자 · 앱 이름 꼬리 숨김, `<details class="mnav"><summary>메뉴</summary>…</details>` 보임, 큰 제목 42 · 구역 제목 28, 구역 여백 56/20, 판 여백 32/24.
  - 누르는 것은 모두 `min-height:44px`.
- 미리보기: `/preview?w=pc|tablet|phone` → iframe 폭 100% · 834px · 390px.
- 내보낸 시안.html 은 CSS를 안에 품은 한 파일이라 어디서나 열린다.

## 확인

- `cargo build --release` 가 경고 없이 끝나는가
- 도구 화면에서 상단바 넷 · 블록 넣기 · 순서 · 2단/3단 · 블록 모음 · 태블릿 폭 · 폰 폭이 모두 바뀌는가
- web-fix-craft 의 `검수.py` 로 여덟 화면 크기 검수를 통과하는가
- 내보낸 시안.html 을 따로 열어도 같은 모양인가
