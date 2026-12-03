#!/usr/bin/env python3
"""차트 지표 계산 (표준 라이브러리만 사용).

사용법:
    python3 scripts/indicators.py reports/2026-W49/data/430690.json [--json]

입력: [{"date":"YYYY-MM-DD","open":..,"high":..,"low":..,"close":..,"volume":..}, ...]
      날짜 순서는 자동 정렬. high/low/volume이 없으면 해당 지표는 생략.
"""
import json
import sys


def sma(values, n):
    if len(values) < n:
        return None
    return sum(values[-n:]) / n


def ema_series(values, n):
    if len(values) < n:
        return []
    k = 2 / (n + 1)
    out = [sum(values[:n]) / n]
    for v in values[n:]:
        out.append(v * k + out[-1] * (1 - k))
    return out  # out[i] 는 values[n-1+i] 시점의 값


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    gains, losses = [], []
    for a, b in zip(closes[:-1], closes[1:]):
        d = b - a
        gains.append(max(d, 0))
        losses.append(max(-d, 0))
    avg_g = sum(gains[:n]) / n
    avg_l = sum(losses[:n]) / n
    for g, l in zip(gains[n:], losses[n:]):  # Wilder 평활
        avg_g = (avg_g * (n - 1) + g) / n
        avg_l = (avg_l * (n - 1) + l) / n
    if avg_l == 0:
        return 100.0
    rs = avg_g / avg_l
    return 100 - 100 / (1 + rs)


def macd(closes, fast=12, slow=26, signal=9):
    if len(closes) < slow + signal:
        return None
    ef = ema_series(closes, fast)
    es = ema_series(closes, slow)
    ef = ef[slow - fast:]  # slow 시작점에 맞춤
    line = [a - b for a, b in zip(ef, es)]
    sig = ema_series(line, signal)
    hist_now = line[-1] - sig[-1]
    hist_prev = line[-2] - sig[-2] if len(sig) >= 2 else None
    cross = "없음"
    if hist_prev is not None:
        if hist_prev <= 0 < hist_now:
            cross = "골든크로스(시그널 상향 돌파)"
        elif hist_prev >= 0 > hist_now:
            cross = "데드크로스(시그널 하향 돌파)"
    return {"macd": line[-1], "signal": sig[-1], "hist": hist_now, "cross": cross}


def bollinger_pctb(closes, n=20, k=2):
    if len(closes) < n:
        return None
    w = closes[-n:]
    m = sum(w) / n
    sd = (sum((x - m) ** 2 for x in w) / n) ** 0.5
    if sd == 0:
        return None
    upper, lower = m + k * sd, m - k * sd
    return {"upper": upper, "mid": m, "lower": lower, "pctb": (closes[-1] - lower) / (upper - lower)}


def analyze(rows):
    rows = sorted(rows, key=lambda r: r["date"])
    closes = [float(r["close"]) for r in rows]
    if len(closes) < 2:
        raise SystemExit("데이터가 2개 미만입니다.")
    res = {"기준일": rows[-1]["date"], "데이터수": len(closes), "종가": closes[-1]}

    res["일간%"] = (closes[-1] / closes[-2] - 1) * 100
    if len(closes) >= 6:
        res["주간%(5거래일)"] = (closes[-1] / closes[-6] - 1) * 100
    if len(closes) >= 21:
        res["월간%(20거래일)"] = (closes[-1] / closes[-21] - 1) * 100

    for n in (5, 20, 60, 120):
        res[f"MA{n}"] = sma(closes, n)
    mas = [res["MA5"], res["MA20"], res["MA60"], res["MA120"]]
    if all(m is not None for m in mas):
        if mas[0] > mas[1] > mas[2] > mas[3]:
            res["배열"] = "정배열"
        elif mas[0] < mas[1] < mas[2] < mas[3]:
            res["배열"] = "역배열"
        else:
            res["배열"] = "혼조"
    # MA5/MA20 크로스
    if len(closes) >= 21:
        prev = (sma(closes[:-1], 5) or 0) - (sma(closes[:-1], 20) or 0)
        now = res["MA5"] - res["MA20"]
        res["MA5/20 크로스"] = ("골든크로스" if prev <= 0 < now else
                               "데드크로스" if prev >= 0 > now else "없음")

    res["RSI14"] = rsi(closes)
    res["MACD"] = macd(closes)
    res["볼린저"] = bollinger_pctb(closes)

    window = rows[-250:]
    highs = [float(r.get("high", r["close"])) for r in window]
    lows = [float(r.get("low", r["close"])) for r in window]
    hi, lo = max(highs), min(lows)
    res["52주(최대250일) 고가"] = hi
    res["52주 저가"] = lo
    res["고가 대비%"] = (closes[-1] / hi - 1) * 100
    res["저가 대비%"] = (closes[-1] / lo - 1) * 100
    res["52주 위치(0~1)"] = (closes[-1] - lo) / (hi - lo) if hi > lo else None

    if all("volume" in r for r in rows[-20:]) and len(rows) >= 20:
        vols = [float(r["volume"]) for r in rows]
        v20 = sma(vols, 20)
        res["거래량비(5일/20일)"] = sma(vols, 5) / v20 if v20 else None

    # 최근 20거래일 지지/저항 후보
    recent = rows[-20:]
    res["최근20일 고가"] = max(float(r.get("high", r["close"])) for r in recent)
    res["최근20일 저가"] = min(float(r.get("low", r["close"])) for r in recent)

    # 단순 추세 판정
    score = 0
    if res["MA20"] is not None:
        score += 1 if closes[-1] > res["MA20"] else -1
    if res["MA60"] is not None:
        score += 1 if closes[-1] > res["MA60"] else -1
    if res["MA20"] is not None and res["MA60"] is not None:
        score += 1 if res["MA20"] > res["MA60"] else -1
    if res["MACD"]:
        score += 1 if res["MACD"]["hist"] > 0 else -1
    res["추세"] = "상승" if score >= 2 else "하락" if score <= -2 else "횡보"
    res["추세점수(-4~4)"] = score
    return res


def fmt(v):
    if isinstance(v, float):
        return f"{v:,.2f}"
    if isinstance(v, dict):
        return ", ".join(f"{k}={fmt(x)}" for k, x in v.items())
    return "데이터 부족" if v is None else str(v)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    merged = {}
    for path in args:  # 여러 파일(기간별 조회 결과)을 날짜 기준으로 합침
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):  # PlayMCP 응답 원본 {"ok":..,"data":{"rows":[...]}} 도 허용
            data = data.get("data", data)
            data = data.get("rows", data) if isinstance(data, dict) else data
            if isinstance(data, dict):
                data = next((v for v in data.values() if isinstance(v, list)), [])
        for r in data:
            d = str(r["date"]).replace("-", "")
            merged[d] = {**r, "date": f"{d[:4]}-{d[4:6]}-{d[6:8]}"}
    res = analyze(list(merged.values()))
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for k, v in res.items():
            print(f"{k}: {fmt(v)}")


if __name__ == "__main__":
    main()
