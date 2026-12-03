# 주간 주식 리서치 하네스

매주 한 번 예약 작업으로 실행되는 멀티 에이전트 리서치입니다.
Leader · Researcher 1(뉴스) · Researcher 2(재무·공시) · Researcher 3(차트) · Reviewer가 순서대로 일하고, 결과를 `reports/YYYY-Www/final.md`로 커밋한 뒤 카카오톡으로 요약을 보냅니다.

## 구성
```
CLAUDE.md                 전체 흐름, 포트폴리오, 규칙, 일정, 출력 형식
AGENTS.md                 에이전트 역할·모델·넘겨주는 형식
.claude/agents/           에이전트별 지침 (모델·추론 강도는 frontmatter)
  leader.md               Opus 5.5 / medium
  researcher-1-news.md    Sonnet 5.5 / medium
  researcher-2-filings.md Sonnet 5.5 / medium
  researcher-3-chart.md   Opus 5.5 / medium
  reviewer.md             Opus 5.5 / xhigh
scripts/indicators.py     차트 지표 계산 (표준 라이브러리만 사용)
scripts/kakao_split.py    카톡 190자 분할
reports/                  주차별 결과 (자동 생성)
```

## 운영 메모
- **보유 종목이 바뀌면** `CLAUDE.md` 2절만 고쳐서 push하면 다음 실행부터 반영됩니다.
- **일정 추가·수정**도 `CLAUDE.md` 2절 "주요 일정"에서 합니다.
- 예약 작업의 메인 세션은 오케스트레이터(순서·파일 관리)만 맡으므로 Sonnet으로 충분합니다. 각 역할의 모델은 에이전트 파일과 CLAUDE.md 1절 표에서 정합니다.
- 결과를 커밋하려면 예약 작업에 이 저장소가 **쓰기(push) 권한**으로 연결되어 있어야 합니다.
- 이 하네스는 어떤 거래도 실행하지 않습니다. 결과는 리서치 관찰 리스트입니다.
