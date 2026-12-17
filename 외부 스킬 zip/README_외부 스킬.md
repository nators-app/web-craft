# 외부 스킬 모음 — 디자인부 [#04] 밍밍

작가님 말씀(2026-12-01): 「ui-ux-pro-max-skil, unslop, humanizer 을 설치해서 이방에 적용해주고 C:\Dev_debug\AI Nators\98_페이지 레이아웃\_Skill(배포용) 에도 별도의 외부 스킬로 모아줘」

우리가 만든 스킬(web-go-craft 등)과 섞이지 않게 `외부 스킬\` 에 따로 둔다. 모두 공개 저장소에서 받은 그대로이고, 고친 곳은 아래 표에 적었다.

## 들어 있는 것

| 스킬 | 하는 일 | 가져온 곳 · 판 | 라이선스 | 고친 것 |
|---|---|---|---|---|
| ui-ux-pro-max | 화면 디자인 자료 사전: UI 꼴 · 색 조합 · 글꼴 짝 · UX 지침 · 차트 · 기술별 요령을 검색해 디자인 방향과 점검표를 낸다 | github.com/nextlevelbuilder/ui-ux-pro-max-skill · 커밋 8dcc92c (2026-11-30) · 판 2.15.0 | MIT | 시험용 폴더(scripts/tests) 뺌 |
| humanizer | 글에서 AI 티(과장 · 판에 박힌 대비 · 셋씩 나열 · 남발된 줄표 등)를 걷어내고 쓴 사람 목소리로 고쳐 쓴다 | github.com/blader/humanizer · 커밋 a32f244 (2026-11-19) · 판 4.0.0 | MIT | 없음 (SKILL.md 와 LICENSE 만) |
| unslop (글) | 글의 AI 티를 찾아 고칠 거리로 내거나(cleanup) 다시 쓴다(rewrite). 작가님 글 견본으로 목소리를 익히는 teach · mimic 도 있다 | github.com/theclaymethod/unslop · 커밋 0f4a07f (2026-11-14) · 판 2.3.0 | MIT (README 와 SKILL.md 에 적힘, LICENSE 파일 없음 — LICENSE-NOTE.txt) | evals · plans · docs 뺌 |
| unslop-audit (디자인) | 만들어 둔 화면에서 AI 가 만든 티(옆 강조 띠 · 보라 그라데이션 · 아이콘 칸 격자 · 뻔한 문구 등)를 찾아 고칠 계획서를 쓴다. 코드는 고치지 않는다 | github.com/0design/unslop-skill 의 skills/audit · 커밋 12a35cc (2026-11-06) | 코드 MIT · 규칙 글 CC BY 4.0 (UNSLOP by Oleg.Design) | 스킬 이름 `audit` → `unslop-audit` (흔한 이름이라 겹치지 않게) |

「unslop」이라는 이름의 스킬이 두 갈래라, 글 쪽과 디자인 쪽을 둘 다 담았다. 하나만 쓰실 거면 말씀해 주시면 나머지를 `_trash` 로 옮긴다.

## 설치 (작가님이 하실 일)

- Claude 앱(claude.ai)의 설정에서 스킬을 올리는 곳에 `묶음\` 의 .zip 을 하나씩 올린다. 올린 스킬은 이 프로젝트 방에서도 쓰인다.
- Claude Code 를 쓰는 곳이면 `묶음\외부스킬_전체.zip` 을 풀어 `원본\<스킬 이름>\` 폴더를 `%USERPROFILE%\.claude\skills\` 아래로 복사해도 된다. (파일이 141개라 풀어 두지 않고 묶음으로만 둔다.)

## 쓰려면 필요한 것

- ui-ux-pro-max: 검색 도구가 Python 3 으로 돈다(바깥 상자 없음, 인터넷 없이 자료 파일만 읽음).
- unslop (글): 검사 도구가 Python 3.8 이상. `scripts/wiki_sync.py` 만 위키백과에 접속한다(돌릴 때만).
- unslop-audit (디자인): 검사 도구가 Node.js 20 이상. 규칙 사전(canon)은 바깥 서버 `https://oleg.design/unslop/mcp` 에서 읽는다 — 스킬만 설치하면 규칙 사전 없이 기계 검사만 되고 「통과」 판정은 내지 않는다. 바깥 서버를 연결하는 일은 작가님이 정하실 일이다.
- humanizer: 글만 있다(도구 없음).

## 받으며 한 점검

- 우리 보안 점검(web-security-craft 의 보안점검.py)으로 비밀값 유출을 찾았다 — 찾은 것 없음.
- 도구 파일을 읽어 바깥 접속을 찾았다: ui-ux-pro-max 본 도구는 바깥 접속 없음 · unslop(글)은 wiki_sync.py 한 곳 · unslop-audit 은 위 규칙 사전 주소 한 곳.
- 남의 프로그램이라 이 대화방에서는 도구를 실행하지 않았다(받기 · 읽기 · 묶기만).

## 이 방(밍밍)에서 쓰는 법

- 시안을 만들거나 고칠 때(web-go-craft 2번 · 3번): ui-ux-pro-max 의 우선순위 표(접근성 → 누름 → 성능 → 꼴 고르기 → 반응형 …)와 납품 전 점검표로 한 번 더 본다.
- 시안을 내보내기 전(web-fix-craft 뒤): unslop-audit 의 눈으로 「AI 티」를 찾는다 — 작가님이 늘 빼라고 하신 이모지 · 그림자 · 그라데이션 · 큰 사진과 같은 갈래다.
- 작가님 · 다른 탭이 읽을 글(제작사양서 · 작업지시서 · 전달): humanizer 와 unslop(글)의 기준으로 과장 · 판에 박힌 문장을 걷어낸다. 두 스킬은 영어 글 기준이라, 우리 한국어 글에는 원리만 빌려 쓴다.
