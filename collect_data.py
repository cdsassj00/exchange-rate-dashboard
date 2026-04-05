"""
collect_data.py
GitHub Actions가 매일 실행하는 Python 스크립트
- 환율 데이터를 API에서 가져와서 data.json에 저장
- HTML은 이 JSON을 읽어서 화면에 표시
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))

def collect():
    # 무료 환율 API (frankfurter.app)
    url = "https://api.frankfurter.app/latest?from=USD&to=KRW,JPY,EUR,GBP,CNY"
    
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as res:
            api_data = json.loads(res.read().decode())
        
        rates = api_data.get("rates", {})
        result = {
            "updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M (KST)"),
            "base": "USD",
            "rates": {
                "KRW": {"value": rates.get("KRW", 0), "name": "한국 원", "flag": "🇰🇷"},
                "JPY": {"value": rates.get("JPY", 0), "name": "일본 엔", "flag": "🇯🇵"},
                "EUR": {"value": rates.get("EUR", 0), "name": "유럽 유로", "flag": "🇪🇺"},
                "GBP": {"value": rates.get("GBP", 0), "name": "영국 파운드", "flag": "🇬🇧"},
                "CNY": {"value": rates.get("CNY", 0), "name": "중국 위안", "flag": "🇨🇳"},
            }
        }
    except Exception as e:
        # API 실패 시 샘플 데이터
        print(f"API 호출 실패: {e}, 샘플 데이터 사용")
        result = {
            "updated": datetime.now(KST).strftime("%Y-%m-%d %H:%M (KST)"),
            "base": "USD",
            "rates": {
                "KRW": {"value": 1380.50, "name": "한국 원", "flag": "🇰🇷"},
                "JPY": {"value": 149.82, "name": "일본 엔", "flag": "🇯🇵"},
                "EUR": {"value": 0.92, "name": "유럽 유로", "flag": "🇪🇺"},
                "GBP": {"value": 0.79, "name": "영국 파운드", "flag": "🇬🇧"},
                "CNY": {"value": 7.24, "name": "중국 위안", "flag": "🇨🇳"},
            }
        }

    # history 누적
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            old = json.load(f)
            history = old.get("history", [])
    except:
        history = []

    # 오늘 KRW 기록 추가 (최대 30일)
    today = datetime.now(KST).strftime("%m/%d")
    history.append({"date": today, "krw": result["rates"]["KRW"]["value"]})
    history = history[-30:]
    result["history"] = history

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 데이터 수집 완료: {result['updated']}")
    print(f"   USD/KRW = {result['rates']['KRW']['value']}")

if __name__ == "__main__":
    collect()
