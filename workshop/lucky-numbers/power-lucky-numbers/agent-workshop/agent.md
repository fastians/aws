# Agent Workshop — AI Agents Guide

Strands Agents SDK + Amazon Bedrock 기반 에이전트 예제 모음입니다.

## 공통 설정

- **SDK**: `strands-agents`
- **기본 모델**: `us.amazon.nova-pro-v1:0` (cross-region inference profile)
- **자격증명**: `workshop/.env` (python-dotenv로 로드)

---

## 에이전트 목록

### 1. Basic Agent — `basic_agent.py`

내장 도구만 사용하는 가장 단순한 에이전트.

| 항목 | 내용 |
|------|------|
| 모델 | `us.amazon.nova-pro-v1:0` |
| 도구 | `calculator`, `current_time` (strands-agents-tools) |

```bash
python basic_agent.py
```

---

### 2. Modular Agent — `modular_agent.py`

`tools/` 패키지의 커스텀 도구를 사용하는 에이전트.

| 항목 | 내용 |
|------|------|
| 모델 | `us.amazon.nova-pro-v1:0` |
| 도구 | `weather`, `classify_complaint` (커스텀) |

**커스텀 도구**

- `weather` — 도시명으로 날씨 예보 조회
- `classify_complaint` — 민원 텍스트를 카테고리로 분류 (Bedrock 호출)

```bash
python modular_agent.py
```

---

### 3. MCP Agent — `mcp_agent.py`

AWS Documentation MCP Server에 연결해 AWS 공식 문서를 검색하는 에이전트.

| 항목 | 내용 |
|------|------|
| 모델 | `us.amazon.nova-pro-v1:0` |
| 도구 | MCP 도구 (awslabs.aws-documentation-mcp-server) |
| 전송 | stdio (`uvx` 실행) |

```bash
python mcp_agent.py
```

---

### 4. Reasoning Agent — `reasoning.py`

Extended Thinking(Interleaved Thinking)을 활성화한 고급 추론 에이전트.

| 항목 | 내용 |
|------|------|
| 모델 | `us.anthropic.claude-sonnet-4-6` |
| 도구 | `calculator`, `current_time` |
| 기능 | `interleaved-thinking-2025-05-14` (beta), budget 8,000 tokens |

도구 호출 후 Claude가 즉시 반성(reflection)하며 계획을 동적으로 조정합니다.

```bash
python reasoning.py
```

---

## 프로젝트 구조

```
agent-workshop/
├── basic_agent.py          # 내장 도구 에이전트
├── modular_agent.py        # 커스텀 도구 에이전트
├── mcp_agent.py            # MCP 연동 에이전트
├── reasoning.py            # Extended Thinking 에이전트
├── agent.md                # 이 문서
└── tools/
    ├── __init__.py
    ├── weather_tool.py
    └── complaint_classifier_tool.py
```
