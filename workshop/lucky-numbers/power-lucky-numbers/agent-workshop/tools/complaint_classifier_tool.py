"""
Complaint Classifier Tool
- 민원 내용을 받아 카테고리(교통, 환경, 복지, 기타)로 분류하는 @tool 함수
- 키워드 기반 규칙으로 분류 (LLM 없이 독립 실행 가능)
"""

from strands import tool


# 카테고리별 키워드 사전 (한국어 + 영어 병행)
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "교통": [
        # 한국어
        "도로", "차선", "신호등", "교통", "버스", "지하철", "주차", "과속",
        "횡단보도", "자전거", "킥보드", "택시", "차량", "운전", "사고",
        "정체", "막힘", "노면", "포트홀", "가로등", "정류장",
        # 영어
        "traffic", "road", "signal", "bus", "subway", "parking", "speeding",
        "crosswalk", "bicycle", "scooter", "taxi", "vehicle", "driving",
        "accident", "congestion", "pothole", "streetlight", "stop",
    ],
    "환경": [
        # 한국어
        "쓰레기", "소음", "악취", "매연", "먼지", "미세먼지", "오염",
        "폐기물", "분리수거", "재활용", "하수", "하천", "공원", "나무",
        "벌레", "해충", "방역", "청소", "위생", "냄새",
        # 영어
        "garbage", "trash", "noise", "odor", "smell", "exhaust", "dust",
        "pollution", "waste", "recycling", "sewage", "river", "park",
        "pest", "sanitation", "cleaning", "hygiene",
    ],
    "복지": [
        # 한국어
        "복지", "노인", "장애", "어린이", "보육", "의료", "병원", "지원",
        "급여", "수당", "보조금", "취약계층", "돌봄", "요양", "사회서비스",
        "임산부", "청년", "실업", "고용", "주거",
        # 영어
        "welfare", "elderly", "disability", "children", "childcare",
        "medical", "hospital", "support", "subsidy", "allowance",
        "care", "nursing", "social service", "pregnant", "youth",
        "unemployment", "employment", "housing",
    ],
}


@tool
def classify_complaint(complaint_text: str) -> dict:
    """
    Classify a citizen complaint into one of the predefined categories.

    Args:
        complaint_text (str): The complaint text submitted by a citizen

    Returns:
        dict: Classification result containing category, confidence score,
              matched keywords, and the original complaint text
    """
    if not complaint_text or not complaint_text.strip():
        return {
            "category": "기타",
            "confidence": 0.0,
            "matched_keywords": [],
            "complaint_text": complaint_text,
            "reason": "빈 민원 내용입니다.",
        }

    text_lower = complaint_text.lower()
    scores: dict[str, int] = {cat: 0 for cat in CATEGORY_KEYWORDS}
    matched: dict[str, list[str]] = {cat: [] for cat in CATEGORY_KEYWORDS}

    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                scores[category] += 1
                matched[category].append(kw)

    best_category = max(scores, key=lambda c: scores[c])
    best_score = scores[best_category]

    if best_score == 0:
        return {
            "category": "기타",
            "confidence": 1.0,
            "matched_keywords": [],
            "complaint_text": complaint_text,
            "reason": "일치하는 키워드가 없어 기타로 분류되었습니다.",
        }

    total_matches = sum(scores.values())
    confidence = round(best_score / total_matches, 2) if total_matches > 0 else 0.0

    return {
        "category": best_category,
        "confidence": confidence,
        "matched_keywords": matched[best_category],
        "complaint_text": complaint_text,
        "all_scores": scores,
    }
