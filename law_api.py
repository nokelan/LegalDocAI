import httpx
from typing import Optional

LAW_BASE = "https://www.law.go.kr/DRF"


async def _get(url: str, params: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url, params=params)
            r.raise_for_status()
            return r.json()
    except httpx.TimeoutException:
        raise RuntimeError("법제처 API 응답 시간 초과 (10초). 잠시 후 다시 시도하세요.")
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"법제처 API 오류: HTTP {e.response.status_code}")
    except Exception as e:
        raise RuntimeError(f"법제처 API 연결 실패: {str(e)}")


async def search_law(keyword: str, api_key: str, display: int = 5) -> dict:
    return await _get(f"{LAW_BASE}/lawSearch.do", {
        "OC": api_key, "target": "law", "type": "JSON",
        "query": keyword, "display": display, "page": 1, "sort": "lasc",
    })


async def get_law_text(law_id: str, api_key: str) -> dict:
    return await _get(f"{LAW_BASE}/lawService.do", {
        "OC": api_key, "target": "law", "type": "JSON", "ID": law_id,
    })


async def get_law_article(mst: str, jo_code: str, api_key: str) -> dict:
    return await _get(f"{LAW_BASE}/lawService.do", {
        "OC": api_key, "target": "law", "type": "JSON", "MST": mst, "JO": jo_code,
    })


async def search_precedent(keyword: str, api_key: str, display: int = 5) -> dict:
    return await _get(f"{LAW_BASE}/lawSearch.do", {
        "OC": api_key, "target": "prec", "type": "JSON",
        "query": keyword, "display": display, "page": 1,
    })


async def get_precedent_text(prec_id: str, api_key: str) -> dict:
    return await _get(f"{LAW_BASE}/lawService.do", {
        "OC": api_key, "target": "prec", "type": "JSON", "ID": prec_id,
    })
