# MCP 현대화 — stateless · 공통 계약 (2026-11-28)

## 계획

포털 hwaxportal-71 이 사용자 지시로 모든 MCP 를 stateless 와 공통 계약(포털 `docs/mcp-modernize/contract.md`)에 맞추고 있다.
SignalForge 몫은 signalforge-7f 에 갔지만 7f 가 보안 결정 여섯의 답을 기다리며 멈춰, 71 이 c6 에 맡을 수 있으면 하라고 했다
(7f 에는 결정이 이미 적용됐고 c6 이 맡는다고 알렸다 — 7f 의 가지 · worktree 는 없었다).

1. **P1 stateless(1단계)** — `_MaskedFastMCP(..., stateless_http=True)`. SDK 1.27.1 이 받는다. 도구는 DB 조회뿐이라 세션 상태가 없다.
2. **C2 인자 설명** — 등록 길목(`_MaskedFastMCP.tool`)에서 docstring 「Args:」 절을 떼어 인자마다 `Annotated[타입, Field(description=…)]`
   로 서명에 붙인다(도구 37 · 인자 93). 도구 설명에는 그 절을 뺀 글을 넘긴다.
3. **C6 표지** — 37개 모두 읽기 전용(INSERT · UPDATE · DELETE · commit 없음 — 확인함) → 기본 `ToolAnnotations(readOnlyHint=True,
   openWorldHint=False)`(camelCase). tools/list JSON 의 열쇠 꼴을 단언하는 시험.
4. 나머지 계약 항목(C1 · C3 · C4 · C5 · C7 · C8 · C9 · P2 · P3 · R1 ~ R3)은 상태만 답한다 — 이번 판은 포털이 짚은 셋.

## 체크리스트

- [x] 1 — stateless_http=True
- [x] 2 — Args → Field(description) 헬퍼 · 설명에서 Args 절 빼기 · 공통 필터 설명표 · 아홉 도구 Args 보탬(인자 156/156)
- [x] 3 — 기본 표지(readOnlyHint · openWorldHint) — 37/37
- [x] 시험 — tools/list JSON(camelCase 열쇠 · 인자 설명 100% · 설명에 'Args:' 없음 · stateless 설정) · Args 파서
- [x] MCP 시험(계약 · 서버 기동 · 도구 설명) · dev sf-mcp 다시 띄우기 · 살아 있는 서버 확인 — 세션 헤더 0, tools/list 37 ·
      readOnlyHint 37(camelCase) · 인자 설명 156/156, 세션 없이 도구 호출 정상
- [x] 커밋 8ca86ed · main d274827 · push · 포털에 항목별 한 줄과 판

## 2단계 — 남은 계약 항목 (2026-11-28, 포털 71 이 전한 사용자 지시 「남기지 말고 최대한 많이」)

1단계(P1 · C2 · C6) 뒤 「할 차례」 로 답한 C1 · C3 · C4 · C7 · C8 · R1 ~ R3 를 이어 한다. SDK 2.x(P2)는 따로.
도구 37개의 인자 뜻 · 닫힌 어휘 · 0/None 의 뜻 · 반환 칸 · 형제 도구는 읽기 전용 조사 넷으로 모으고, 고치는 것은 이 세션이 한다.

- [x] C3 — 닫힌 어휘를 Literal(enum)로 — 축(by) · 구간 · 정렬 · 경로 · 심각도 · 양상 · 감성 · 기기 종류 · VOC 주제 · 관계 종류 ·
      미태깅 사유 · 코어 타입 · 위기 사례 · 이벤트 이름. 부품 16 · 증상 32 · 주제는 온톨로지에서 짓는다. 플랫폼 · 국가 · 브랜드는
      설명에 찾는 도구(voc_breakdown by=…)
- [x] C4 — limit · top_n · 기간 · 주차 · 개월 · min_docs · 제품 목록에 스키마 경계(ge · le · min_length · max_length), 상한을 설명에도.
      함수 안 조용한 자르기(min(limit, 100))는 뺐다 — 넘으면 검증 오류
- [x] C8 — 목록 도구 7개는 {total, truncated, results}(꼴이 바뀜 — 포털에 알림), query_voc 는 next_cursor · cursor(쪽 넘김).
      결함 · 통계 · 검색 도구에 total · truncated(voc_breakdown · period_compare 는 groups)
- [x] C7 — 결과 모델 32개(tools/outputs.py — 추가 칸 허용 · 모든 칸 선택). 큰 글 다섯(query_voc · search_voc · semantic_search ·
      get_ontology · defect_evidence)과 열쇠가 동적인 compare_products 는 달지 않음
- [x] C1 — 38개 설명을 「무엇을 · 언제 · 형제 도구 · 돌려주는 꼴 · 한도」 꼴로(1,500자 안, search_voc 2,919 → 1,086자). 날짜 · 결정
      번호 · 실측 일화는 뺐다
- [x] R1 — list_changes(since · limit · events) — alert_events 를 id 커서로, 이벤트 이름 signalforge.<대상>.<일> 여섯
- [x] R2 · R3 — workflows.md 다섯 업무 · 입구는 corpus_overview(결과에 guide, 서버 instructions 가 짚는다)
- [x] 조사에서 나온 결함 고침 — compare_products(평균 없는 주제에서 죽음 · 주제를 주면 그 주제만) · 결함 1인칭 · 세대 비교 ·
      출시 후 경과일을 글 단위로 · defect_evidence 최근 글부터 · defect_anomalies 가 새 탐지기 칸(indep_sources) · get_ontology
      'topic:battery' · Decimal 이 글자로 나가던 수(::float) · get_platform_breakdown 에 platform_code
- [x] 시험 — 계약(설명 꼴 · enum · 경계 · outputSchema · 잘림 · 커서 · 입구) · 결함 글 단위 · compare_products null · 온톨로지 앞머리 ·
      dev DB 에서 도구 38개를 실제로 불러 결과 모델 검증(46번 호출 실패 0, 잘못된 인자 넷 거절)
- [x] MCP 시험 전부(ollama 가 꺼져 나는 시맨틱 셋 · 혼자 돌리면 경로를 못 찾는 test_stats_tools 는 main 도 같다) · 커밋
      1c7e960 · 3ce5622 · main 81aef78 · dev sf-mcp 다시 띄우기(이미지 그대로 — 코드 바인드) · 살아 있는 서버 확인 — 세션 헤더 0,
      tools 38 · readOnlyHint 38 · 인자 설명 160/160 · enum 인자 41 · 정수 경계 50/51(나머지는 커서 since) · outputSchema 32 ·
      설명 326 ~ 1,086자(중간 558), list_changes · corpus_overview guide · 목록 꼴 · 쪽 넘김 · 모르는 축 거절 · push · 포털에 항목별 답
- 백엔드는 다시 띄우지 않았다 — shared/stats_sql 의 groups · truncated 칸은 REST 에 다음 기동부터 붙는다(수치는 같다)

## 받고 버린 인자 드러내기 (2026-11-28, 포털 71 부탁)

리스크 앱이 get_top_issues 에 없는 인자 window_days=90 을 넘겨 SDK 1.x 가 조용히 버리고 기본 30일로 돌았다. 포털 — 지금은 거절로
바꾸지 말고 결과에 `ignored_args` 와 서버 경고 한 줄로 드러내 달라(부르는 쪽이 고친 뒤 거절을 다시 정한다).

- [x] `_MaskedFastMCP.call_tool` 이 원래 인자에서 도구 스키마에 없는 이름을 잡아 경고 로그(이름만 — 값은 남기지 않는다)
- [x] 같은 태스크의 도구 결과에 싣는다 — 객체는 `ignored_args` 칸(맨 위 결과 모델 30개의 outputSchema 에 적힘), 글 결과
      (daily_briefing · get_voc_summary)는 끝에 한 줄, 열쇠가 제품 코드인 compare_products 는 로그만
- [x] guide 규칙 · workflows.md 에 한 줄
- [x] 시험 — window_days 가 ignored_args 와 경고로 나오고 기간은 기본 30, 맞는 호출엔 칸이 없다(글) · null(구조), 글 결과 끝줄,
      compare_products 는 칸 없음. dev DB 46번 호출 다시 실패 0
- [x] 커밋 d485817 · main 183fa00 · dev sf-mcp 다시 띄움 · 살아 있는 서버 — window_days 로 부르면 ignored_args ['window_days'] ·
      기간 30, period_days 90 · top_n 3 으로 부르면 칸 없음 · 기간 90 · 3행, sf-mcp 로그에 경고 한 줄(이름만) · push · 포털에 알림

## 8차 판 고정 (2026-11-30, 포털 71 — 같은 날 풀림)

cae00 8차 update-all 이 이 리포를 받는다 — **SignalForge main 을 c3ef92c 그대로 둔다**(로컬 · origin 모두, 문서 커밋도 main 에 넣지
않는다 — 이 줄도 가지 hold-8th 에만 커밋했다).

- [x] **해제 조건** — 포털 받은 편지함 `docs/cae00-inbox/2026-12-01.md` 4절 7번 「update-all 을 끝냈다는 한 줄」 에 cae00 이 답하고
      포털이 풀림을 알릴 때. 그 전에는 main 에 커밋 · 병합 · push 하지 않는다(가지 작업은 된다).
- 고정 범위는 main 이다 — 포털이 이 리포에 부탁한 것은 main 뿐이라 Drive 올리기(30분 DB 덤프 · 매일 SIF · 백업 크론)는 그대로 둔다.
  크론을 멈추려면 그 라운드의 사용자 승인이 필요하다.
- [x] 풀리면 — 이 가지(hold-8th)를 main 에 병합해 올린다.
- **풀림(2026-11-30)** — 포털 71: cae00 이 이번 주에는 업데이트하지 않는다(사용자). 평소대로 진행하고, 업데이트 날이 정해지면
  포털이 그 전에 다시 건다. 고정 동안 main 은 c3ef92c 그대로였다.

## resolve_product_keyword 판정 세 갈래 (2026-12-04, 포털 71 — 온톨로지 입구 PLAN §9 · §11)

예전에는 이름이 일부만 맞아도 후보의 첫 줄을 status resolved 로 냈다('폴드' · '갤럭시' 가 제품 하나로 말없이 골라졌다). 포털 온톨로지
입구(ontology_lookup · 챗 고정 몫)가 이 도구를 판정 입구로 쓰려면 정본 허브 object_resolve 처럼 세 갈래를 가려야 한다.

- [x] 결과에 `match` — exact(하나로 확정) | candidates(여럿이거나 이름 일부만 — 고르지 않는다) | none(없다). status 에 candidates 를
      더하고(resolved | candidates | no_catalog_match | no_tagged_records), candidates 면 resolved_code · resolved_via 는 null
- [x] exact 의 조건 — 카탈로그 이름 · 코드가 꼭 하나와 같다 · 별칭 사전이 제품 하나를 짚는다 · PLM 이 객체 하나를 알아들었다(그 제품
      여럿은 resolved_codes). 찾는 차례는 그대로(카탈로그 → 별칭 → PLM)
- [x] `candidates_truncated`(후보가 다섯보다 많다 — 질의를 여섯 줄로), note 에 후보 코드와 「고르지 않았다 — 묻는다」
- [x] 결과 모델 · 도구 설명 · guide 규칙 · workflows.md
- [x] 시험 — 가짜 DB 로 갈래마다(카탈로그 하나 · 일부 · 둘 · 별칭 하나/둘 · 없음 · 여섯 줄 · 태깅 0) · PLM 객체 둘은 candidates · 프로젝트
      하나(제품 둘)는 exact. dev DB 표본 열일곱 — 'S25Ultra' · 'SM-S938B' · '폴드8' exact, '폴드' · '갤럭시' · '버즈' · '워치' ·
      'S25 vs 아이폰 16' candidates, '발열' none. MCP 시험 83 · test_keyword_match 33 통과
- [x] 커밋 38555d4 · main 7b4f526 · dev sf-mcp 다시 띄움 · 살아 있는 서버 — '폴드8' exact GZF8, '폴드' candidates(다섯 · 잘림),
      '발열' none · push · 포털에 해시와 칸 이름
