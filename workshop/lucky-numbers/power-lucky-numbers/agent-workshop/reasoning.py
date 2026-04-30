"""
Extended Thinking (Interleaved Thinking) Agent Example
- Strands Agents SDK + Amazon Bedrock Claude Sonnet 4 모델 사용
- interleaved-thinking-2025-05-14 베타 기능 활성화
- 도구 호출 후 Claude가 즉시 반성하고 계획을 동적으로 조정

참고: https://aws.amazon.com/blogs/opensource/using-strands-agents-with-claude-4-interleaved-thinking/
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# .env 파일 경로를 명시적으로 지정 (workshop/.env)
env_path = Path(__file__).parent.parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from strands import Agent
from strands.models import BedrockModel
from strands_tools import calculator, current_time

# Claude Sonnet 4 + Interleaved Thinking 설정
# - anthropic_beta: "interleaved-thinking-2025-05-14" 베타 기능 활성화
# - thinking.type: "enabled" — Extended Thinking 활성화
# - thinking.budget_tokens: 모델이 추론에 사용할 최대 토큰 수 (최소 1,500)
bedrock_model = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-6",
    region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
    additional_request_fields={
        "anthropic_beta": ["interleaved-thinking-2025-05-14"],
        "thinking": {
            "type": "enabled",
            "budget_tokens": 8000,  # 추론에 사용할 최대 토큰 예산
        },
    },
)

# 에이전트 생성
agent = Agent(
    model=bedrock_model,
    tools=[calculator, current_time],
    system_prompt=(
        "You are a helpful assistant with extended thinking capabilities. "
        "Use your reasoning ability to carefully analyze problems step by step "
        "before providing answers. Use the available tools when needed."
    ),
)

if __name__ == "__main__":
    # Extended Thinking이 빛을 발하는 복합 추론 문제
    message = """다음 문제를 단계적으로 풀어주세요:

1. 지금 현재 시각을 알려주세요.
2. 만약 어떤 프로젝트가 오늘부터 시작해서 총 127일이 걸린다면,
   완료 예정일은 몇 년 몇 월 몇 일인가요?
3. 그 기간 동안 주말(토·일)을 제외한 실제 업무일은 며칠인가요?
   (계산기를 활용해 정확히 계산해주세요)"""

    print("=== Extended Thinking (Interleaved Thinking) Agent ===")
    print(f"Model  : us.anthropic.claude-sonnet-4-6")
    print(f"Feature: interleaved-thinking-2025-05-14 (beta)")
    print(f"Budget : 8,000 tokens\n")
    print("Question:", message)
    print("\n" + "=" * 55 + "\n")

    agent(message)
