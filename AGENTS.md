# 에이전트 구성

| 에이전트 | 파일 | 모델 | 추론 강도 | 맡는 일 | 결과 파일 |
|---|---|---|---|---|---|
| Leader | `.claude/agents/leader.md` | Opus 5.5 | medium | 총정리, 테마, 상승 예상 종목 정리 | `04_leader.md` |
| Researcher 1 | `.claude/agents/researcher-1-news.md` | Sonnet 5.5 | medium | 이번 주 뉴스 정리 | `01_news.md` |
| Researcher 2 | `.claude/agents/researcher-2-filings.md` | Sonnet 5.5 | medium | 재무·공시 | `02_filings.md` |
| Researcher 3 | `.claude/agents/researcher-3-chart.md` | Opus 5.5 | medium | 차트 분석 | `03_chart.md` |
| Reviewer | `.claude/agents/reviewer.md` | Opus 5.5 | xhigh | 오류 검증, 상승 가능성 독립 판단, 총정리 검증 | `05_review.md` |

메인 세션(오케스트레이터)은 실행 순서와 파일 관리만 맡습니다. 순서는 `CLAUDE.md` 1절을 따릅니다.

```
 ┌ Researcher 1 (뉴스) ┐
 │                     ├─▶ Researcher 3 (차트) ─▶ Leader ─▶ Reviewer ─▶ (수정 필요 시) Leader 1회 ─▶ final.md ─▶ 커밋 ─▶ 카톡
 └ Researcher 2 (공시) ┘
```

## 공통 규칙

- 모든 결과는 `reports/YYYY-Www/` 폴더에 마크다운으로 씁니다. 오케스트레이터가 폴더 경로를 알려줍니다.
- `CLAUDE.md` 0절의 기본 원칙(추측 금지, 출처 표시, 원문 복사 금지, 주문 금지, 계산은 python)을 지킵니다.
- 각 결과 파일 맨 위에는 `작성: <에이전트 이름> / 조사 시각(KST) / 조사 기간`을 씁니다.
- 확인한 사실과 자신의 해석을 구분합니다. 해석에는 `[해석]`을 붙입니다.
- 결과 파일을 쓴 뒤 오케스트레이터에게는 **5줄 이내 요약과 파일 경로만** 돌려줍니다.

## 후보 종목 표 형식 (Researcher 1·2 공통)

각 리서처는 파일 끝에 아래 표를 넣습니다. 오케스트레이터가 이 표를 모아 Researcher 3에게 넘깁니다. 리서처마다 최대 7개입니다.

```
## 후보 종목
| 종목명 | 코드 | 근거 한 줄 | 출처 |
```

## 리뷰어 판정 형식

`05_review.md` 마지막 줄은 정확히 다음 둘 중 하나입니다.
```
판정: 통과
판정: 수정 필요
```
