# Web-Craft — 웹사이트 분석 · 만들기 스킬 모음

참고할 웹사이트를 **보기만 하고 재서(클린룸)** 우리 것으로 새로 짓는 일을 돕는 Claude 스킬 일곱 개와, 함께 쓰는 외부 스킬 두 개를 모은 저장소입니다.

- 만든 곳: Nators.app 디자인부 [#04] 밍밍 (사이트맵 및 화면 스킨 디자인)
- 지금 판: **모음집 V.1.0.01** (스킬 1.3판) — 바뀐 내용은 [판 기록](판%20기록.md)

## 스킬 일곱

| 스킬 | 하는 일 | 부르는 말 |
|---|---|---|
| [web-turbo](skills/web-turbo/SKILL.md) | 질문지 다섯 문항(주소 · 방향성 · 남길 요소 · 뺄 요소 · 보안 규격)을 받고 아래 넷을 차례로 돌려 시안 한 세트를 만든다 | `/web-turbo`, 「한 번에 다 해줘」 |
| [web-go-craft](skills/web-go-craft/SKILL.md) (메인) | 클린룸 분석 → 블록 뽑기 → 순정 Rust 조립도구 → 시안 → 분석 노트 · 제작사양서 · 작업지시서 → 레이아웃 목록.xlsx. 레이아웃 찾기 · 보내기도 한다 | `/web-go-craft <주소>`, 「이 사이트 분석해서 레이아웃 만들어」 |
| [web-fix-craft](skills/web-fix-craft/SKILL.md) | PC · 태블릿 · 폰에서 깨지는 곳을 다듬고 여덟 화면 크기로 검수 | `/web-fix-craft`, 「폰에서 깨져」 |
| [web-security-craft](skills/web-security-craft/SKILL.md) | 화이트 해커 입장의 점검: API 키 · 계정 유출, 시안 · 조립도구 허점, 배포 머리말 | `/web-security-craft`, 「보안 점검해」 |
| [web-trash-craft](skills/web-trash-craft/SKILL.md) | 최종 전달 파일만 남기고 버전 · 사본 · 찌꺼기를 `_trash` 로 버전별로 옮긴다 (지우지 않음) | `/web-trash-craft`, 「찌꺼기 정리해」 |
| [web-search](skills/web-search/SKILL.md) | 원하는 느낌을 듣고 분석할 참고 디자인 사이트를 찾아 3~5곳을 고른다 | `/web-search <느낌>` |
| [web-learn](skills/web-learn/SKILL.md) | 쌓인 분석 노트에서 UI · UX 원리를 모아 원리 사전 · 퀴즈 · 점검표로 공부 | `/web-learn`, 「퀴즈 내줘」 |

스킬끼리 이어지는 모양은 [스킬 지도](자료/스킬%20지도.md)에 한 장으로 있습니다.

```
/web-search ──▶ /web-go-craft ──▶ /web-fix-craft ──▶ /web-security-craft ──▶ /web-trash-craft
 (참고 찾기)     (분석 · 시안)      (세 기기 검수)       (보안 점검)              (정리)
                     │
                     └──▶ /web-learn (쌓인 분석으로 원리 공부)

/web-turbo = go → fix → security → trash 를 한 번에
```

## 폴더

| 폴더 · 파일 | 무엇 |
|---|---|
| `skills/` | 스킬 일곱의 원본 (SKILL.md · 도구 · 참고 문서). 판마다 무엇이 바뀌었는지 여기서 비교됩니다 |
| `스킬 zip/` | 위 일곱을 하나씩 묶은 zip — Claude 앱에 올릴 때 씁니다 |
| `외부 스킬 zip/` | 함께 쓰는 남의 스킬 둘과 그 설명서 (아래) |
| `자료/스킬 지도.md` | 스킬 흐름 그림과 명령 표 |
| `판 기록.md` | 모음집 판 · 스킬 판마다 고친 것 |

## 설치

- **Claude 앱**: 설정의 Customize > Skills → 「+」 → 「+ Create skill」 → 「Upload a skill」에 `스킬 zip/` 의 zip 을 하나씩 올립니다.
- **Claude Code**: `skills/` 아래 스킬 폴더를 `%USERPROFILE%\.claude\skills\` (맥 · 리눅스는 `~/.claude/skills/`) 아래로 복사합니다.

## 쓰려면 필요한 것

- web-go-craft 의 조립도구: Rust(cargo). 없으면 같은 기능의 HTML 조립도구를 임시로 씁니다.
- web-fix-craft 검수 · web-security-craft 점검 · web-trash-craft 정리: Python 3. 검수는 Playwright 와 크롬이 있어야 화면을 찍습니다.
- web-go-craft 의 분석: CraftAnything MCP. 없으면 같은 PC 의 브라우저 도구로 재고, 그 사실을 분석 노트에 적습니다.

## 외부 스킬 (남의 것 — 받은 그대로)

| 스킬 | 하는 일 | 가져온 곳 | 라이선스 |
|---|---|---|---|
| ui-ux-pro-max | 화면 디자인 자료 사전(UI 꼴 · 색 조합 · 글꼴 짝 · UX 지침)과 납품 전 점검표 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) · 커밋 8dcc92c · 판 2.15.0 | MIT |
| unslop-audit | 만든 화면에서 AI 가 만든 티를 찾아 고칠 계획서를 쓴다 (코드는 고치지 않음) | [0design/unslop-skill](https://github.com/0design/unslop-skill) 의 skills/audit · 커밋 12a35cc | 코드 MIT · 규칙 글 CC BY 4.0 (UNSLOP by Oleg.Design) |

- 각 zip 안에 원래 LICENSE 파일이 그대로 들어 있습니다. 고친 것은 시험용 폴더를 뺀 것(ui-ux-pro-max)과 이름을 `audit` → `unslop-audit` 로 바꾼 것뿐입니다.
- 자세한 출처 · 고친 것 · 필요한 것은 [외부 스킬 설명서](외부%20스킬%20zip/README_외부%20스킬.md)에 있습니다.
- 글 다듬기 쪽 외부 스킬(humanizer · unslop)은 웹 만들기 · 분석이 아니라서 넣지 않았습니다.

## 지키는 약속

- 남의 사이트는 **보기만** 합니다. 계산된 모양 값(크기 · 간격 · 색 관계)만 재고, 코드 · 글 · 그림 · 로고 · 이름 · 숫자를 옮기지 않습니다.
- 남의 사이트를 두드리거나 시험 공격을 하지 않습니다. 보안 점검은 우리 것에만 합니다.
- 코드를 짓기 전에 작가님 허락을 받습니다.
- 파일은 지우지 않습니다 — 정리는 `_trash` 로 옮기기까지, 지우기는 작가님이 합니다.
- 비밀값은 앞 4글자만 적고, 열쇠 파일은 어디에도 옮기지 않습니다.

## 판 올리는 법

이 저장소는 디자인부 [#04] 밍밍이 맡습니다. 새 판은 이렇게 올립니다.

1. `skills/` 원본을 고치고, `스킬 zip/` 을 원본에서 다시 묶습니다.
2. `판 기록.md` 맨 위에 날짜 · 판 · 고친 것을 한 줄 적고, 이 README 의 「지금 판」을 바꿉니다.
3. 커밋 제목은 `모음집 V.x.y.zz — <무엇을 고쳤나>` 로 합니다.
4. 같은 판 이름으로 태그를 답니다 (예: `v1.0.01`). 옛 판은 태그로 언제든 꺼내 볼 수 있습니다.

| 태그 | 판 | 날짜 |
|---|---|---|
| `v1.0.01` | 모음집 V.1.0.01 (스킬 1.3판) — 첫 등록 | 2026-12-17 |
