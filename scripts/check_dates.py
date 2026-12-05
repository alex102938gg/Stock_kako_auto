#!/usr/bin/env python3
"""리포트의 날짜·요일 점검 (표준 라이브러리만 사용).

사용법:
    python3 scripts/check_dates.py reports/2026-W49/*.md [--year 2026] [--from 2026-12-01 --to 2026-12-05]

찾는 형식: 2026-12-04, 2026.12.04, 20261204, 12/4, 12월 4일 (+ 바로 뒤 괄호 요일 "(목)" 또는 "목요일")
점검:
  ERROR   요일이 날짜와 맞지 않음
  WARNING --from/--to 조사 기간 밖 날짜 (일정·과거 비교 문맥이면 무시해도 됨)
  INFO    주말 날짜 (국내 종가가 붙어 있으면 확인 필요)
"""
import datetime as dt
import re
import sys

WD = "월화수목금토일"
PAT = re.compile(
    r"(?P<y>20\d{2})[-./]?(?P<m>[01]?\d)[-./]?(?P<d>[0-3]?\d)(?!\d)"
    r"|(?<![\d/])(?P<m2>1[0-2]|0?[1-9])/(?P<d2>[0-3]?\d)(?![\d/])"
    r"|(?P<m3>1[0-2]|[1-9])월\s?(?P<d3>[0-3]?\d)일"
)
WD_PAT = re.compile(r"\s?\(?\s?([월화수목금토일])(?:요일)?\s?\)?")


def parse_args(argv):
    opts = {"year": dt.date.today().year, "from": None, "to": None}
    files, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a in ("--year", "--from", "--to"):
            v = argv[i + 1]
            opts[a[2:]] = int(v) if a == "--year" else dt.date.fromisoformat(v)
            i += 2
        else:
            files.append(a)
            i += 1
    return files, opts


def main():
    files, o = parse_args(sys.argv[1:])
    if not files:
        raise SystemExit(__doc__)
    counts = {"ERROR": 0, "WARNING": 0, "INFO": 0}
    for path in files:
        with open(path, encoding="utf-8") as f:
            for ln, line in enumerate(f, 1):
                for m in PAT.finditer(line):
                    g = m.groupdict()
                    try:
                        if g["y"]:
                            d = dt.date(int(g["y"]), int(g["m"]), int(g["d"]))
                        elif g["m2"]:
                            d = dt.date(o["year"], int(g["m2"]), int(g["d2"]))
                        else:
                            d = dt.date(o["year"], int(g["m3"]), int(g["d3"]))
                    except ValueError:
                        continue
                    ctx = line.strip()[:80]
                    w = WD_PAT.match(line, m.end())
                    if w and w.group(1) != WD[d.weekday()]:
                        counts["ERROR"] += 1
                        print(f"ERROR   {path}:{ln} {d} 은(는) {WD[d.weekday()]}요일인데 '{w.group(1)}'로 적힘 | {ctx}")
                    if o["from"] and o["to"] and not (o["from"] <= d <= o["to"]):
                        counts["WARNING"] += 1
                        print(f"WARNING {path}:{ln} 조사 기간 밖 날짜 {d} | {ctx}")
                    if d.weekday() >= 5:
                        counts["INFO"] += 1
                        print(f"INFO    {path}:{ln} 주말 날짜 {d}({WD[d.weekday()]}) | {ctx}")
    print(f"# ERROR {counts['ERROR']} / WARNING {counts['WARNING']} / INFO {counts['INFO']}")


if __name__ == "__main__":
    main()
