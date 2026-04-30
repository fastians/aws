# AWS Strands Agent Workshop

Amazon Bedrock과 [Strands Agents SDK](https://github.com/strands-agents/sdk-python)를 활용한 AI 에이전트 실습 프로젝트입니다.

## 프로젝트 구조

```
workshop/
├── .env                          # AWS 자격증명 및 환경변수
└── lucky-numbers/
    └── power-lucky-numbers/
        └── agent-workshop/
            ├── basic_agent.py        # 기본 에이전트 (calculator, current_time)
            ├── modular_agent.py      # 모듈형 에이전트 (커스텀 도구)
            ├── reasoning.py          # Extended Thinking 에이전트 (Claude Sonnet 4)
            └── tools/
                ├── weather_tool.py           # 날씨 예보 도구
                └── complaint_classifier_tool.py  # 민원 분류 도구
```

## 에이전트 예제

### 1. Basic Agent (`basic_agent.py`)
- 모델: `us.amazon.nova-pro-v1:0`
- 도구: `calculator`, `current_time` (strands-agents-tools 내장)
- 현재 시각 조회 및 수식 계산 데모

### 2. Modular Agent (`modular_agent.py`)
- 모델: `us.amazon.nova-pro-v1:0`
- 도구: `weather` (날씨 예보), `classify_complaint` (민원 분류)
- 커스텀 도구를 `tools/` 패키지로 분리한 구조

### 3. Reasoning Agent (`reasoning.py`)
- 모델: `us.anthropic.claude-sonnet-4-6`
- 기능: Extended Thinking (Interleaved Thinking) — `interleaved-thinking-2025-05-14` 베타
- 복합 추론 문제(날짜 계산, 업무일 산정 등) 단계적 풀이 데모

## 커스텀 도구

| 도구 | 설명 |
|------|------|
| `weather(city, forecast_days)` | 도시명과 예보 일수를 받아 시뮬레이션 날씨 데이터 반환 |
| `classify_complaint(complaint_text)` | 민원 텍스트를 교통 / 환경 / 복지 / 기타로 분류 |

## 시작하기

### 사전 요구사항
- Python 3.12+
- AWS 계정 및 Bedrock 모델 접근 권한

### 설치

```bash
cd workshop
python -m venv venv
source venv/bin/activate
pip install strands-agents strands-agents-tools python-dotenv
```

### 환경변수 설정

`workshop/.env` 파일에 AWS 자격증명을 설정합니다:

```env
AWS_DEFAULT_REGION=us-east-1
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_SESSION_TOKEN=...
```

### 실행

```bash
cd workshop/lucky-numbers/power-lucky-numbers/agent-workshop

# 기본 에이전트
python basic_agent.py

# 모듈형 에이전트 (날씨 + 민원 분류)
python modular_agent.py

# Extended Thinking 에이전트
python reasoning.py
```
