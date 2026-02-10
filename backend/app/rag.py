from __future__ import annotations

import os
import re
from typing import Any

from .services.data_go_kr import DataGoKrClient
from .llm import generate_reply


HANGUL_TOKEN = re.compile(r"[가-힣]{2,}")


def extract_drug_name(text: str | None) -> str | None:
    if not text:
        return None
    candidates = HANGUL_TOKEN.findall(text)
    if not candidates:
        return None
    # Heuristic: choose the longest token
    return max(candidates, key=len)


def _first_item(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    if not payload:
        return None
    # data.go.kr format: body -> items -> [..]
    body = payload.get("body") if isinstance(payload, dict) else None
    if not isinstance(body, dict):
        return None
    items = body.get("items")
    if isinstance(items, list) and items:
        return items[0]
    return None


def build_context(item_name: str, client: DataGoKrClient) -> dict[str, Any]:
    easy = _first_item(client.get_easy_drug_info(item_name))
    dur_prdlst = _first_item(client.get_dur_prdlst_info(item_name))
    prmsn = _first_item(client.get_drug_prdt_prmsn_info(item_name))
    msup = _first_item(client.get_msup_cmpn_meft_info(item_name))

    return {
        "itemName": item_name,
        "easy": easy,
        "dur_prdlst": dur_prdlst,
        "prmsn": prmsn,
        "msup": msup,
    }


def determine_sources(context: dict[str, Any]) -> list[str]:
    sources: list[str] = []
    if context.get("easy"):
        sources.append("e약은요")
    if context.get("dur_prdlst"):
        sources.append("DUR")
    if context.get("prmsn"):
        sources.append("제품허가")
    if context.get("msup"):
        sources.append("복약지도")
    return sources


def render_context_text(context: dict[str, Any]) -> str:
    easy = context.get("easy") or {}
    prmsn = context.get("prmsn") or {}
    dur = context.get("dur_prdlst") or {}
    msup = context.get("msup") or {}

    parts = [f"[약 이름]: {context.get('itemName')}"]

    def add(label: str, value: Any):
        if value:
            parts.append(f"[{label}]: {value}")

    add("효능", easy.get("efcyQesitm"))
    add("주의사항", easy.get("atpnQesitm"))
    add("상호작용", easy.get("intrcQesitm"))
    add("부작용", easy.get("seQesitm"))
    add("용법", prmsn.get("udDocId") or prmsn.get("useMethodQesitm"))
    add("DUR_병용금기", dur.get("mixtrg_yn"))
    add("복용_유의", msup.get("seMeth"))

    return "\n".join(parts)


def safe_reply_fallback() -> str:
    return "죄송해요, 정확한 정보를 찾지 못했어요. 약사님께 확인해 주세요."


def should_escalate(patient_question: str) -> bool:
    red_flags = [
        "숨이", "호흡", "가슴", "흉통", "실신", "경련",
        "임신", "수유", "소아", "영아", "고령",
        "알레르기", "두드러기", "쇼크",
        "복용 중단", "용량 변경", "과다 복용",
        "자살", "극단적",
    ]
    return any(flag in patient_question for flag in red_flags)


def build_prompt(patient_question: str, context_text: str, sources: list[str]) -> str:
    source_line = ", ".join(sources) if sources else "확인 불가"
    return f"""
너는 약국의 친절한 AI 도우미야. 아래 [공식 약 정보]에 있는 내용만 근거로 답해줘.
정보에 없는 내용은 절대로 추측하지 말고, 약사에게 확인하도록 안내해.

[공식 약 정보]
{context_text}

[환자 질문]
{patient_question}

[지침]
1) 반드시 한국어, 해요체로 2~3문장.
2) 가능한 경우 쉬운 말로 설명.
3) 내용이 불충분하면 "약사님께 확인해 주세요"로 마무리.
4) 응답 마지막에 반드시 출처를 한 줄로 붙여: "(출처: {source_line})"
"""


def build_response_text(patient_question: str, context_text: str, sources: list[str]) -> str:
    if not context_text.strip():
        return safe_reply_fallback()
    prompt = build_prompt(patient_question, context_text, sources)
    try:
        if os.getenv("LLM_DISABLED") == "1":
            reply = "?? ?? ???? ?? ????. ???? ??? ???."
        else:
            reply = generate_reply(prompt)
        if "(출처:" not in reply:
            source_line = ", ".join(sources) if sources else "확인 불가"
            reply = f"{reply}\n(출처: {source_line})"
        return reply
    except Exception:
        return safe_reply_fallback()
