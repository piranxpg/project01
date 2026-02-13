# 국내 ETF 수익률 대시보드

국내 ETF의 **일간/주간/월간/년간 수익률**을 한 화면에서 확인할 수 있는 간단한 Flask 웹앱입니다.

## 실행 방법

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

브라우저에서 `http://localhost:8000` 접속.

## 동작 방식

- `pykrx`로 ETF 전체 종가를 조회합니다.
- 기준일(가장 최근 거래일)과 각 기간 시작일(최근 거래 가능일)을 찾아 수익률을 계산합니다.
- API `/api/returns`가 JSON 데이터를 반환하고, 메인 화면에서 표로 렌더링합니다.
