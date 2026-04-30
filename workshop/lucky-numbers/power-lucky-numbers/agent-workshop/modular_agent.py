"""
Modular Strands Agent Example
- 커스텀 도구(weather, classify_complaint)를 tools 패키지에서 임포트
- AWS 자격증명은 workshop/.env에서 로드
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# .env 파일 경로를 명시적으로 지정 (workshop/.env)
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from strands import Agent
from strands.models import BedrockModel
from tools import weather, classify_complaint

# BedrockModel 명시적 설정 - cross-region inference profile 사용
bedrock_model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
)

# 에이전트 생성 - 커스텀 도구 등록
agent = Agent(
    model=bedrock_model,
    tools=[weather, classify_complaint],
    system_prompt=(
        "당신은 날씨 정보와 민원 분류를 도와주는 공공서비스 어시스턴트입니다. "
        "weather 도구로 날씨를 조회하고, classify_complaint 도구로 민원을 분류하세요. "
        "classify_complaint 도구를 사용할 때는 반드시 사용자가 제공한 민원 원문을 "
        "그대로 complaint_text 인자에 전달하세요. 절대 번역하거나 수정하지 마세요."
    ),
)

if __name__ == "__main__":
    print("=== Modular Strands Agent ===\n")

    # 날씨 조회 테스트
    print("--- [1] 날씨 조회 ---")
    agent("서울의 3일치 날씨 예보를 알려주세요.")

    print("\n--- [2] 민원 분류 ---")
    complaints = [
        "우리 동네 버스 정류장 앞 신호등이 고장났어요. 빨리 수리해주세요.",
        "아파트 단지 내 쓰레기 분리수거가 제대로 안 되고 악취가 심합니다.",
        "노인 돌봄 서비스 신청 방법을 알고 싶습니다.",
    ]
    for complaint in complaints:
        print(f"\n민원: {complaint}")
        # 각 민원을 독립적인 에이전트 인스턴스로 처리 (컨텍스트 오염 방지)
        complaint_agent = Agent(
            model=bedrock_model,
            tools=[classify_complaint],
            system_prompt=(
                "당신은 민원 분류 전문 어시스턴트입니다. "
                "classify_complaint 도구를 사용할 때는 반드시 사용자가 제공한 "
                "민원 원문을 그대로 complaint_text 인자에 전달하세요."
            ),
        )
        complaint_agent(f"다음 민원을 분류해주세요: {complaint}")
