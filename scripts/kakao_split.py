#!/usr/bin/env python3
"""카카오톡 '나에게 보내기'용 분할기.

사용법:
    python3 scripts/kakao_split.py reports/2026-W49/kakao.txt [--limit 190]

- 빈 줄 두 개 이상("\n\n")으로 구분된 덩어리를 한 메시지로 봅니다.
- 덩어리가 길면 줄 단위, 그래도 길면 글자 단위로 나눕니다.
- 각 메시지 앞에 [i/n] 번호를 붙이고, 번호를 포함해 limit 자 이하인지 검사합니다.
- 결과는 JSON 배열로 출력합니다(각 원소 = 보낼 메시지 하나).
"""
import json
import sys


def split_block(block, limit):
    out, cur = [], ""
    for line in block.split("\n"):
        while len(line) > limit:
            if cur:
                out.append(cur)
                cur = ""
            out.append(line[:limit])
            line = line[limit:]
        cand = f"{cur}\n{line}" if cur else line
        if len(cand) > limit:
            out.append(cur)
            cur = line
        else:
            cur = cand
    if cur:
        out.append(cur)
    return out


def main():
    args = sys.argv[1:]
    limit = 190
    if "--limit" in args:
        i = args.index("--limit")
        limit = int(args[i + 1])
        del args[i:i + 2]
    if not args:
        raise SystemExit(__doc__)
    with open(args[0], encoding="utf-8") as f:
        text = f.read().strip()

    prefix_room = 10  # "[10/12] " 정도의 여유
    body_limit = limit - prefix_room
    pieces = []
    for block in [b.strip() for b in text.split("\n\n") if b.strip()]:
        pieces.extend(split_block(block, body_limit))

    n = len(pieces)
    msgs = [f"[{i}/{n}] {p}" for i, p in enumerate(pieces, 1)]
    bad = [(i, len(m)) for i, m in enumerate(msgs, 1) if len(m) > limit]
    if bad:
        raise SystemExit(f"limit 초과 메시지: {bad}")
    print(json.dumps(msgs, ensure_ascii=False, indent=2))
    print(f"# 메시지 {n}개, 최대 {max(len(m) for m in msgs)}자", file=sys.stderr)


if __name__ == "__main__":
    main()
