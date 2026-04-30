"""
MCP Agent Example
- Strands Agents SDK + AWS Documentation MCP Server 연동
- mcp.stdio_client와 StdioServerParameters를 사용해 MCP 서버에 연결
- MCPClient를 통해 AWS 문서 검색 도구를 에이전트에 등록
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# .env 파일 경로를 명시적으로 지정 (workshop/.env)
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from mcp import StdioServerParameters
from mcp import stdio_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# BedrockModel 설정 - cross-region inference profile 사용
bedrock_model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    region_name=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
)

# MCPClient 생성 - stdio transport로 AWS Documentation MCP Server에 연결
mcp_client = MCPClient(
    lambda: stdio_client(
        StdioServerParameters(
            command="uvx",
            args=["awslabs.aws-documentation-mcp-server@latest"],
            env={"FASTMCP_LOG_LEVEL": "ERROR"},  # 불필요한 로그 억제
        )
    )
)

if __name__ == "__main__":
    print("=== MCP Agent (AWS Documentation) ===\n")

    # context manager로 MCP 연결 수명주기 관리
    with mcp_client:
        tools = mcp_client.list_tools_sync()
        print(f"사용 가능한 MCP 도구 ({len(tools)}개):")
        for t in tools:
            print(f"  - {t.tool_name}")
        print()

        agent = Agent(
            model=bedrock_model,
            tools=tools,
            system_prompt=(
                "You are a helpful AWS expert assistant. "
                "Use the AWS documentation tools to provide accurate and up-to-date answers."
            ),
        )

        agent("AWS Lambda란 무엇인가요? 주요 특징을 간략히 설명해주세요.")
