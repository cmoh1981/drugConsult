import os

from app.rag import determine_sources, build_response_text


def test_determine_sources_all():
    context = {
        "easy": {"efcyQesitm": "a"},
        "dur_prdlst": {"mixtrg_yn": "Y"},
        "prmsn": {"useMethodQesitm": "x"},
        "msup": {"seMeth": "y"},
    }
    sources = determine_sources(context)
    assert sources == ["e약은요", "DUR", "제품허가", "복약지도"]


def test_build_response_text_appends_sources_when_missing():
    os.environ["LLM_DISABLED"] = "1"
    reply = build_response_text(
        "테스트 질문",
        "컨텍스트",
        ["e약은요", "DUR"],
    )
    assert "(출처:" in reply
