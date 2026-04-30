# Design Document

## Strands Agent Workshop — 프로젝트 구조 재구성

---

## Overview

이 설계 문서는 `agent-workshop/` 디렉터리에 평탄하게 배치된 4개의 에이전트 스크립트를
에이전트별 폴더 분리, 공통 유틸리티 통합, 테스트 코드 정리를 통해 유지보수 가능한 구조로
재구성하는 방법을 기술합니다.

### 핵심 목표

- **중복 제거**: `.env` 로딩과 `BedrockModel` 생성 코드를 `utils/`로 통합
- **격리성**: 각 에이전트를 독립 폴더(`agents/{type}/agent.py`)에 배치하여 독립 실행 가능
- **테스트 가능성**: `tools/`의 순수 함수들을 `pytest`로 검증
- **학습 친화성**: 워크샵 참가자가 에이전트 유형별로 코드를 탐색하기 쉬운 구조

### 현재 구조 vs 목표 구조

```
# 현재 (평탄한 구조)
agent-workshop/
├── basic_agent.py
├── modular_agent.py
├── reasoning.py
├── mcp_agent.py
└── tools/
    ├── __init__.py
    ├── weather_tool.py
    └── complaint_classifier_tool.py

# 목표 (계층적 구조)
agent-workshop/
├── agents/
│   ├── basic/agent.py
│   ├── modular/agent.py
│   ├── reasoning/agent.py
│   └── mcp/agent.py
├── tools/
│   ├── __init__.py
│   ├── weather_tool.py
│   └── complaint_classifier_tool.py
├── utils/
│   ├── __init__.py
│   ├── config.py
│   └── bedrock.py
├── tests/
│   ├── __init__.py
│   ├── test_weather_tool.py
│   ├── test_complaint_classifier_tool.py
│   └── test_utils.py
├── requirements.txt
└── README.md
```

---

## Architecture

### 레이어 구조

```
┌─────────────────────────────────────────────────────┐
│                   agents/ (진입점)                   │
│  basic/  │  modular/  │  reasoning/  │  mcp/        │
└──────────┬─────────────────────────────┬────────────┘
           │                             │
┌──────────▼──────────┐   ┌─────────────▼────────────┐
│     tools/ (도구)    │   │     utils/ (공통 유틸)    │
│  weather_tool.py    │   │  config.py (env 로딩)     │
│  complaint_tool.py  │   │  bedrock.py (모델 팩토리) │
└─────────────────────┘   └──────────────────────────┘
           │                             │
┌──────────▼─────────────────────────────▼────────────┐
│              외부 의존성                              │
│  strands-agents  │  Amazon Bedrock  │  MCP Server   │
└─────────────────────────────────────────────────────┘
```

### 의존성 방향

- `agents/*` → `utils/`, `tools/`, `strands`, `strands_tools`
- `tools/*` → `strands` (`@tool` 데코레이터)
- `utils/*` → `strands.models`, `dotenv`
- `tests/*` → `tools/`, `utils/` (외부 API 호출 없음)

### Python 경로 전략

각 `agents/{type}/agent.py`는 프로젝트 루트(`agent-workshop/`)를 `sys.path`에 추가하여
`tools`와 `utils` 패키지를 임포트합니다.

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
```

---

## Components and Interfaces

### 1. `utils/config.py` — 환경변수 로더

```python
def load_env() -> dict[str, str]:
    """
    workshop/.env 파일을 로드하고 AWS 환경변수 딕셔너리를 반환한다.
    AWS_DEFAULT_REGION이 없으면 "us-east-1"을 기본값으로 사용한다.
    """
```

- `.env` 파일 탐색: `Path(__file__)` 기준으로 `workshop/.env` 경로를 동적으로 계산
- 반환값: `{"AWS_DEFAULT_REGION": str, "AWS_ACCESS_KEY_ID": str, ...}`
- 부작용: `os.environ`에 변수 설정 (dotenv 표준 동작)

### 2. `utils/bedrock.py` — BedrockModel 팩토리

```python
def create_bedrock_model(
    model_id: str = "us.amazon.nova-pro-v1:0",
    additional_request_fields: dict | None = None,
) -> BedrockModel:
    """
    BedrockModel 인스턴스를 생성하여 반환한다.
    region_name은 환경변수 AWS_DEFAULT_REGION에서 읽으며 기본값은 "us-east-1"이다.
    """
```

### 3. `utils/__init__.py` — 패키지 노출

```python
from .config import load_env
from .bedrock import create_bedrock_model

__all__ = ["load_env", "create_bedrock_model"]
```

### 4. `tools/weather_tool.py` — 날씨 도구

기존 코드 유지. `@tool` 데코레이터로 정의된 `weather(city, forecast_days)` 함수.

```python
@tool
def weather(city: str, forecast_days: int = 3) -> dict:
    ...
```

### 5. `tools/complaint_classifier_tool.py` — 민원 분류 도구

기존 코드 유지. `@tool` 데코레이터로 정의된 `classify_complaint(complaint_text)` 함수.

```python
@tool
def classify_complaint(complaint_text: str) -> dict:
    ...
```

### 6. `agents/basic/agent.py`

```python
# utils로 초기화
from utils import load_env, create_bedrock_model
from strands_tools import calculator, current_time

load_env()
model = create_bedrock_model()
agent = Agent(model=model, tools=[calculator, current_time], ...)
```

### 7. `agents/modular/agent.py`

```python
from utils import load_env, create_bedrock_model
from tools import weather, classify_complaint

load_env()
model = create_bedrock_model()
agent = Agent(model=model, tools=[weather, classify_complaint], ...)
```

### 8. `agents/reasoning/agent.py`

```python
from utils import load_env
from utils.bedrock import create_bedrock_model
from strands_tools import calculator, current_time

load_env()
# Claude Sonnet 4 + Interleaved Thinking 전용 설정
model = create_bedrock_model(
    model_id="us.anthropic.claude-sonnet-4-6",
    additional_request_fields={
        "anthropic_beta": ["interleaved-thinking-2025-05-14"],
        "thinking": {"type": "enabled", "budget_tokens": 8000},
    },
)
agent = Agent(model=model, tools=[calculator, current_time], ...)
```

### 9. `agents/mcp/agent.py`

```python
from utils import load_env, create_bedrock_model
from mcp import StdioServerParameters, stdio_client
from strands.tools.mcp import MCPClient

load_env()
model = create_bedrock_model()
mcp_client = MCPClient(lambda: stdio_client(StdioServerParameters(...)))
```

---

## Data Models

### WeatherResponse

```python
# weather() 반환 타입
{
    "city": str,                    # 입력 도시명
    "forecast_days": int,           # 요청한 예보 일수 (1-7)
    "forecast": list[ForecastItem], # 일별 예보 리스트
    "note": str,                    # 시뮬레이션 안내 문구
}

# ForecastItem
{
    "date": str,        # "YYYY-MM-DD" 형식
    "condition": str,   # 날씨 상태 (맑음, 흐림, 비 등)
    "temp_high": int,   # 최고 기온 (°C)
    "temp_low": int,    # 최저 기온 (°C)
    "humidity": int,    # 습도 (%)
}

# 에러 응답
{"error": "forecast_days must be between 1 and 7"}
```

### ComplaintClassificationResult

```python
# classify_complaint() 정상 반환 타입
{
    "category": Literal["교통", "환경", "복지", "기타"],
    "confidence": float,            # 0.0 ~ 1.0
    "matched_keywords": list[str],  # 일치한 키워드 목록
    "complaint_text": str,          # 원본 민원 텍스트
    "all_scores": dict[str, int],   # 카테고리별 점수 (정상 분류 시)
}

# 빈 입력 반환 타입
{
    "category": "기타",
    "confidence": 0.0,
    "matched_keywords": [],
    "complaint_text": str,
    "reason": str,
}
```

### EnvConfig

```python
# load_env() 반환 타입 (참고용)
{
    "AWS_DEFAULT_REGION": str,      # 기본값: "us-east-1"
    "AWS_ACCESS_KEY_ID": str,       # optional
    "AWS_SECRET_ACCESS_KEY": str,   # optional
    "AWS_SESSION_TOKEN": str,       # optional
}
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

이 프로젝트의 핵심 로직은 `tools/` 패키지의 두 순수 함수(`weather`, `classify_complaint`)입니다.
두 함수 모두 외부 API를 호출하지 않으며 입력에 따라 결정론적으로 동작하므로 property-based testing에 적합합니다.
`utils/`의 함수들은 환경변수 기본값 처리 등 단순한 동작이므로 예시 기반 테스트로 충분합니다.

### Property 1: 범위 밖 forecast_days는 항상 에러를 반환한다

*For any* 정수 `n`이 1 미만이거나 7 초과일 때, `weather(city, n)`은 반드시
`{"error": "forecast_days must be between 1 and 7"}` 키를 포함한 딕셔너리를 반환한다.

**Validates: Requirements 7.2**

### Property 2: 유효한 입력에 대해 weather()는 올바른 구조를 반환한다

*For any* 비어있지 않은 도시명 문자열 `city`와 1 이상 7 이하의 정수 `n`에 대해,
`weather(city, n)`의 반환값은 `city`, `forecast_days`, `forecast`, `note` 키를 포함하며,
`forecast` 리스트의 길이는 `n`과 같고, 각 항목은 `date`, `condition`, `temp_high`, `temp_low`, `humidity` 키를 포함한다.

**Validates: Requirements 7.3, 7.4**

### Property 3: 공백 입력에 대해 classify_complaint()는 항상 기타/0.0을 반환한다

*For any* 공백 문자(스페이스, 탭, 개행 등)만으로 구성된 문자열 `s`에 대해,
`classify_complaint(s)`는 `category`가 `"기타"`이고 `confidence`가 `0.0`인 딕셔너리를 반환한다.

**Validates: Requirements 8.2**

### Property 4: 임의의 텍스트에 대해 classify_complaint()는 항상 유효한 카테고리를 반환한다

*For any* 문자열 `text`에 대해, `classify_complaint(text)`의 반환값에서 `category` 필드는
반드시 `["교통", "환경", "복지", "기타"]` 중 하나이다.

**Validates: Requirements 8.5**

---

## Error Handling

### utils/config.py

| 상황 | 처리 방법 |
|------|-----------|
| `.env` 파일 없음 | `dotenv`가 조용히 무시, 환경변수는 시스템 환경에서 읽음 |
| `AWS_DEFAULT_REGION` 미설정 | `os.environ.get("AWS_DEFAULT_REGION", "us-east-1")`로 기본값 반환 |

### utils/bedrock.py

| 상황 | 처리 방법 |
|------|-----------|
| `model_id` 미전달 | 기본값 `"us.amazon.nova-pro-v1:0"` 사용 |
| Bedrock 인증 실패 | `BedrockModel` 생성 시점이 아닌 첫 호출 시 예외 발생 (strands 표준 동작) |

### tools/weather_tool.py

| 상황 | 처리 방법 |
|------|-----------|
| `forecast_days < 1` 또는 `> 7` | `{"error": "forecast_days must be between 1 and 7"}` 반환 |
| 알 수 없는 도시명 | 기온 오프셋 0으로 처리 (시뮬레이션이므로 에러 없음) |

### tools/complaint_classifier_tool.py

| 상황 | 처리 방법 |
|------|-----------|
| 빈 문자열 또는 공백만 입력 | `{"category": "기타", "confidence": 0.0, ...}` 반환 |
| 키워드 미일치 | `{"category": "기타", "confidence": 1.0, ...}` 반환 |

### agents/mcp/agent.py

| 상황 | 처리 방법 |
|------|-----------|
| MCP 서버 연결 실패 | `MCPClient` context manager 진입 시 예외 발생, 오류 메시지 출력 후 종료 |
| `uvx` 미설치 | `FileNotFoundError` 발생, README에 설치 안내 명시 |

---

## Testing Strategy

### 테스트 범위

테스트는 외부 API(Amazon Bedrock, MCP 서버)를 호출하지 않는 순수 함수에 집중합니다.
에이전트 통합 테스트는 워크샵 실습 중 수동으로 검증합니다.

```
tests/
├── test_weather_tool.py          # weather() 함수 단위 테스트 + property 테스트
├── test_complaint_classifier_tool.py  # classify_complaint() 함수 단위 테스트 + property 테스트
└── test_utils.py                 # load_env(), create_bedrock_model() 단위 테스트
```

### Property-Based Testing

property-based testing 라이브러리로 **Hypothesis**를 사용합니다.

```
pip install hypothesis
```

각 property 테스트는 최소 100회 반복 실행됩니다 (`@settings(max_examples=100)`).

#### test_weather_tool.py

```python
from hypothesis import given, settings
from hypothesis import strategies as st

# Property 1: 범위 밖 forecast_days는 항상 에러 반환
# Feature: strands-agent-workshop, Property 1: 범위 밖 forecast_days는 항상 에러를 반환한다
@given(
    city=st.text(min_size=1),
    days=st.one_of(
        st.integers(max_value=0),
        st.integers(min_value=8)
    )
)
@settings(max_examples=100)
def test_weather_invalid_days_returns_error(city, days):
    result = weather(city, days)
    assert "error" in result

# Property 2: 유효한 입력에 대해 올바른 구조 반환
# Feature: strands-agent-workshop, Property 2: 유효한 입력에 대해 weather()는 올바른 구조를 반환한다
@given(
    city=st.text(min_size=1),
    days=st.integers(min_value=1, max_value=7)
)
@settings(max_examples=100)
def test_weather_valid_input_returns_correct_structure(city, days):
    result = weather(city, days)
    assert "city" in result
    assert "forecast_days" in result
    assert "forecast" in result
    assert "note" in result
    assert len(result["forecast"]) == days
    for item in result["forecast"]:
        assert all(k in item for k in ["date", "condition", "temp_high", "temp_low", "humidity"])
```

#### test_complaint_classifier_tool.py

```python
from hypothesis import given, settings
from hypothesis import strategies as st

VALID_CATEGORIES = {"교통", "환경", "복지", "기타"}

# Property 3: 공백 입력은 항상 기타/0.0 반환
# Feature: strands-agent-workshop, Property 3: 공백 입력에 대해 classify_complaint()는 항상 기타/0.0을 반환한다
@given(text=st.text(alphabet=st.characters(whitespace=True), min_size=0))
@settings(max_examples=100)
def test_whitespace_input_returns_other_zero(text):
    result = classify_complaint(text)
    assert result["category"] == "기타"
    assert result["confidence"] == 0.0

# Property 4: 임의의 텍스트는 항상 유효한 카테고리 반환
# Feature: strands-agent-workshop, Property 4: 임의의 텍스트에 대해 classify_complaint()는 항상 유효한 카테고리를 반환한다
@given(text=st.text())
@settings(max_examples=100)
def test_any_text_returns_valid_category(text):
    result = classify_complaint(text)
    assert result["category"] in VALID_CATEGORIES
```

### 단위 테스트 (예시 기반)

#### test_weather_tool.py — 예시 테스트

```python
def test_weather_boundary_min():
    """forecast_days=1 경계값 정상 동작"""
    result = weather("서울", 1)
    assert len(result["forecast"]) == 1

def test_weather_boundary_max():
    """forecast_days=7 경계값 정상 동작"""
    result = weather("서울", 7)
    assert len(result["forecast"]) == 7

def test_weather_default_days():
    """기본값 forecast_days=3"""
    result = weather("서울")
    assert result["forecast_days"] == 3
```

#### test_complaint_classifier_tool.py — 예시 테스트

```python
def test_classify_traffic():
    result = classify_complaint("신호등이 고장났어요")
    assert result["category"] == "교통"

def test_classify_environment():
    result = classify_complaint("쓰레기 악취가 심합니다")
    assert result["category"] == "환경"

def test_classify_welfare():
    result = classify_complaint("노인 돌봄 서비스 신청 방법")
    assert result["category"] == "복지"

def test_classify_no_keyword():
    result = classify_complaint("안녕하세요")
    assert result["category"] == "기타"
    assert result["confidence"] == 1.0

def test_classify_english_keyword():
    result = classify_complaint("traffic signal is broken")
    assert result["category"] == "교통"
```

#### test_utils.py — 예시 테스트

```python
def test_load_env_returns_default_region(monkeypatch):
    """AWS_DEFAULT_REGION 미설정 시 기본값 us-east-1"""
    monkeypatch.delenv("AWS_DEFAULT_REGION", raising=False)
    env = load_env()
    assert env.get("AWS_DEFAULT_REGION", "us-east-1") == "us-east-1"

def test_create_bedrock_model_default_id():
    """model_id 미전달 시 기본 모델 ID 사용"""
    model = create_bedrock_model()
    assert model.config.model_id == "us.amazon.nova-pro-v1:0"

def test_create_bedrock_model_custom_id():
    """custom model_id 전달 시 해당 ID 사용"""
    model = create_bedrock_model(model_id="us.anthropic.claude-sonnet-4-6")
    assert model.config.model_id == "us.anthropic.claude-sonnet-4-6"
```

### 테스트 실행

```bash
# 프로젝트 루트(agent-workshop/)에서 실행
pytest tests/ -v

# property 테스트만 실행
pytest tests/ -v -k "property or hypothesis"

# 커버리지 포함
pytest tests/ --cov=tools --cov=utils --cov-report=term-missing
```

### 테스트 제외 범위

- `agents/*/agent.py`: Amazon Bedrock 호출 포함, 수동 실행으로 검증
- MCP 서버 연결: `uvx` 설치 및 네트워크 필요, 수동 실행으로 검증
