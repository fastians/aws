"""
Basic Strands Agent Example
- Uses strands-agents SDK with Amazon Bedrock (Claude)
- Loads AWS credentials from .env via python-dotenv
- Uses built-in tools: calculator, current_time from strands-agents-tools
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# .env 파일 경로를 명시적으로 지정 (workshop/.env)
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from strands import Agent
from strands.models import BedrockModel
from strands_tools import calculator, current_time

# BedrockModel 명시적 설정 - cross-region inference profile 사용 (on-demand throughput 지원)
# Amazon Nova Pro: 도구 사용을 포함한 멀티턴 스트리밍을 완전히 지원
bedrock_model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
)

# 에이전트 생성 - calculator와 current_time 도구 등록
agent = Agent(
    model=bedrock_model,
    tools=[calculator, current_time],
    system_prompt="You are a helpful assistant. Use the available tools to answer questions accurately.",
)

if __name__ == "__main__":
    message = """다음 두 가지를 알려주세요:
1. 지금 현재 시각은 몇 시인가요?
2. 1234 * 5678 을 계산해주세요."""

    print("=== Basic Strands Agent ===\n")
    agent(message)
