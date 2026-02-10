from __future__ import annotations

from typing import Any
import httpx


DEFAULT_TIMEOUT = httpx.Timeout(8.0, read=10.0)


class DataGoKrClient:
    def __init__(self, service_key: str | None):
        self.service_key = service_key

    def _ensure_key(self) -> str:
        if not self.service_key:
            raise RuntimeError("DATA_GO_KR_SERVICE_KEY is not set")
        return self.service_key

    def _get(self, url: str, params: dict[str, Any]) -> dict[str, Any] | None:
        params = dict(params)
        params["serviceKey"] = self._ensure_key()
        params.setdefault("type", "json")
        try:
            with httpx.Client(timeout=DEFAULT_TIMEOUT) as client:
                resp = client.get(url, params=params)
                resp.raise_for_status()
                return resp.json()
        except Exception:
            return None

    def get_easy_drug_info(self, item_name: str) -> dict[str, Any] | None:
        url = "https://apis.data.go.kr/1471000/DrbEasyDrugInfoService/getDrbEasyDrugList"
        return self._get(url, {"itemName": item_name})

    def get_dur_prdlst_info(self, item_name: str) -> dict[str, Any] | None:
        url = "https://apis.data.go.kr/1471000/DURPrdlstInfoService03/getDurPrdlstInfoList03"
        return self._get(url, {"itemName": item_name})

    def get_dur_irdnt_info(self, ingredient_name: str) -> dict[str, Any] | None:
        url = "https://apis.data.go.kr/1471000/DURIrdntInfoService03/getDurIrdntInfoList03"
        return self._get(url, {"itemName": ingredient_name})

    def get_drug_prdt_prmsn_info(self, item_name: str) -> dict[str, Any] | None:
        url = "https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService07/getDrugPrdtPrmsnInq07"
        return self._get(url, {"item_name": item_name})

    def get_msup_cmpn_meft_info(self, item_name: str) -> dict[str, Any] | None:
        url = "https://apis.data.go.kr/B551182/msupCmpnMeftInfoService/getMeftInfoList"
        return self._get(url, {"itemName": item_name})
