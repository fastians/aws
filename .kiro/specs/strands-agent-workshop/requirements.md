# Requirements Document

## Introduction

Strands Agents SDK 워크샵 프로젝트를 체계적인 구조로 재구성하는 작업입니다.
현재 `agent-workshop/` 디렉터리에 평탄하게 배치된 4개의 에이전트 스크립트와 `tools/` 패키지를
에이전트별 폴더 분리, 공통 유틸리티 통합, 테스트 코드 정리를 통해 유지보수 가능한 프로젝트 구조로 전환합니다.

대상 기술 스택:
- Python 3.12
- strands-agents==1.37.0, strands-agents-tools==0.5.1
- python-dotenv==1.2.2
- Amazon Bedrock (기본 모델: `us.amazon.nova-pro-v1:0`)
- AWS 자격증명: `workshop/.env`에서 로드

---

## Glossary

- **Workshop**: `workshop/lucky-numbers/power-lucky-numbers/agent-workshop/` 경로의 실습 프로젝트 루트
- **Agent**: Strands Agents SDK의 `Agent` 클래스를 사용해 생성된 AI 에이전트 인스턴스
- **Tool**: Strands SDK의 `@tool` 데코레이터로 정의된 함수로, Agent에 등록되어 호출 가능한 기능 단위
- **BedrockModel**: `strands.models.BedrockModel` 클래스로 생성된 Amazon Bedrock 모델 래퍼
- **Basic_Agent**: `calculator`와 `current_time` 내장 도구를 사용하는 기본 에이전트
- **Modular_Agent**: `weather`와 `classify_complaint` 커스텀 도구를 사용하는 모듈형 에이전트
- **Reasoning_Agent**: Extended Thinking(Interleaved Thinking) 기능을 활성화한 추론 에이전트
- **MCP_Agent**: MCP(Model Context Protocol) 서버를 통해 AWS 문서 도구를 사용하는 에이전트
- **Weather_Tool**: 도시명과 예보 일수를 입력받아 시뮬레이션 날씨 데이터를 반환하는 Tool
- **Complaint_Classifier_Tool**: 민원 텍스트를 교통/환경/복지/기타 카테고리로 분류하는 Tool
- **Utils**: 여러 에이전트에서 공통으로 사용하는 설정 로딩, 모델 생성 등의 유틸리티 모듈
- **Project_Root**: 재구성 후 프로젝트의 최상위 디렉터리 (`agent-workshop/`)
- **MCPClient**: `strands.tools.mcp.MCPClient` 클래스로 생성된 MCP 서버 연결 클라이언트

---

## Requirements

### Requirement 1: 프로젝트 디렉터리 구조 재구성

**User Story:** As a 워크샵 참가자, I want 에이전트별로 독립된 폴더 구조를 갖추기를, so that 각 에이전트의 코드와 관련 파일을 쉽게 찾고 독립적으로 실행할 수 있다.

#### Acceptance Criteria

1. THE Project_Root SHALL 다음 최상위 디렉터리를 포함한다: `agents/`, `tools/`, `utils/`, `tests/`
2. THE Project_Root SHALL `agents/` 하위에 `basic/`, `modular/`, `reasoning/`, `mcp/` 디렉터리를 각각 포함한다.
3. THE Project_Root SHALL 각 에이전트 디렉터리에 해당 에이전트의 진입점 스크립트(`agent.py`)를 포함한다.
4. THE Project_Root SHALL `tools/` 디렉터리에 `weather_tool.py`, `complaint_classifier_tool.py`, `__init__.py`를 포함한다.
5. THE Project_Root SHALL `utils/` 디렉터리에 공통 설정 및 모델 생성 유틸리티 모듈을 포함한다.
6. THE Project_Root SHALL `tests/` 디렉터리에 각 에이전트 및 도구에 대한 테스트 파일을 포함한다.
7. THE Project_Root SHALL 프로젝트 루트에 `requirements.txt`와 `README.md`를 포함한다.

---

### Requirement 2: 공통 유틸리티 모듈 (`utils/`)

**User Story:** As a 개발자, I want AWS 자격증명 로딩과 BedrockModel 생성 로직을 한 곳에서 관리하기를, so that 각 에이전트 스크립트에서 중복 코드 없이 공통 설정을 재사용할 수 있다.

#### Acceptance Criteria

1. THE Utils SHALL `utils/config.py` 모듈을 통해 `workshop/.env` 파일에서 AWS 자격증명을 로드하는 함수를 제공한다.
2. WHEN `utils/config.py`의 환경변수 로딩 함수가 호출될 때, THE Utils SHALL `AWS_DEFAULT_REGION`이 설정되지 않은 경우 기본값 `"us-east-1"`을 반환한다.
3. THE Utils SHALL `utils/bedrock.py` 모듈을 통해 `model_id`와 선택적 `additional_request_fields`를 인자로 받아 `BedrockModel` 인스턴스를 생성하는 팩토리 함수를 제공한다.
4. WHEN `utils/bedrock.py`의 팩토리 함수가 `model_id` 없이 호출될 때, THE Utils SHALL `"us.amazon.nova-pro-v1:0"`을 기본 모델 ID로 사용한다.
5. THE Utils SHALL `utils/__init__.py`를 통해 `load_env`, `create_bedrock_model` 함수를 패키지 레벨에서 임포트 가능하게 노출한다.

---

### Requirement 3: Basic Agent 모듈화 (`agents/basic/`)

**User Story:** As a 워크샵 참가자, I want Basic Agent를 독립된 폴더에서 실행하기를, so that 내장 도구(calculator, current_time) 사용법을 격리된 환경에서 학습할 수 있다.

#### Acceptance Criteria

1. THE Basic_Agent SHALL `agents/basic/agent.py`에 위치하며 `utils` 패키지를 통해 환경변수와 BedrockModel을 초기화한다.
2. THE Basic_Agent SHALL `strands_tools`의 `calculator`와 `current_time` 도구를 등록한다.
3. WHEN `agents/basic/agent.py`가 직접 실행될 때(`__main__`), THE Basic_Agent SHALL 현재 시각 조회와 수식 계산을 포함한 데모 메시지를 처리한다.
4. THE Basic_Agent SHALL `us.amazon.nova-pro-v1:0` 모델을 사용한다.

---

### Requirement 4: Modular Agent 모듈화 (`agents/modular/`)

**User Story:** As a 워크샵 참가자, I want Modular Agent를 독립된 폴더에서 실행하기를, so that 커스텀 도구 패키지 연동 방법을 학습할 수 있다.

#### Acceptance Criteria

1. THE Modular_Agent SHALL `agents/modular/agent.py`에 위치하며 `utils` 패키지를 통해 환경변수와 BedrockModel을 초기화한다.
2. THE Modular_Agent SHALL 프로젝트 루트의 `tools` 패키지에서 `weather`와 `classify_complaint` 도구를 임포트한다.
3. WHEN `agents/modular/agent.py`가 직접 실행될 때(`__main__`), THE Modular_Agent SHALL 날씨 조회 데모와 3개의 민원 분류 데모를 순서대로 실행한다.
4. WHEN 민원 분류 데모가 실행될 때, THE Modular_Agent SHALL 각 민원을 독립적인 Agent 인스턴스로 처리하여 컨텍스트 오염을 방지한다.
5. THE Modular_Agent SHALL `us.amazon.nova-pro-v1:0` 모델을 사용한다.

---

### Requirement 5: Reasoning Agent 모듈화 (`agents/reasoning/`)

**User Story:** As a 워크샵 참가자, I want Reasoning Agent를 독립된 폴더에서 실행하기를, so that Extended Thinking 기능을 활용한 복합 추론 문제 해결 방법을 학습할 수 있다.

#### Acceptance Criteria

1. THE Reasoning_Agent SHALL `agents/reasoning/agent.py`에 위치하며 `utils` 패키지를 통해 환경변수를 로드한다.
2. THE Reasoning_Agent SHALL `us.anthropic.claude-sonnet-4-6` 모델을 사용하며 `interleaved-thinking-2025-05-14` 베타 기능을 활성화한다.
3. THE Reasoning_Agent SHALL `thinking.budget_tokens`를 8000으로 설정한다.
4. WHEN `agents/reasoning/agent.py`가 직접 실행될 때(`__main__`), THE Reasoning_Agent SHALL 현재 시각, 프로젝트 완료일, 업무일 계산을 포함한 복합 추론 문제를 처리한다.
5. THE Reasoning_Agent SHALL `calculator`와 `current_time` 도구를 등록한다.

---

### Requirement 6: MCP Agent 모듈화 (`agents/mcp/`)

**User Story:** As a 워크샵 참가자, I want MCP Agent를 독립된 폴더에서 실행하기를, so that MCP 서버 연동을 통한 외부 도구 활용 방법을 학습할 수 있다.

#### Acceptance Criteria

1. THE MCP_Agent SHALL `agents/mcp/agent.py`에 위치하며 `utils` 패키지를 통해 환경변수와 BedrockModel을 초기화한다.
2. THE MCP_Agent SHALL `uvx awslabs.aws-documentation-mcp-server@latest` 명령으로 AWS Documentation MCP 서버에 연결한다.
3. WHEN `agents/mcp/agent.py`가 직접 실행될 때(`__main__`), THE MCP_Agent SHALL MCPClient context manager 내에서 사용 가능한 도구 목록을 출력하고 AWS Lambda 설명 질의를 처리한다.
4. THE MCP_Agent SHALL `us.amazon.nova-pro-v1:0` 모델을 사용한다.
5. IF MCP 서버 연결이 실패할 때, THEN THE MCP_Agent SHALL 오류 메시지를 출력하고 프로세스를 종료한다.

---

### Requirement 7: Weather Tool 유지 및 패키지 통합

**User Story:** As a 개발자, I want Weather Tool이 재구성된 `tools/` 패키지에서 동일하게 동작하기를, so that 기존 기능을 유지하면서 구조적 일관성을 확보할 수 있다.

#### Acceptance Criteria

1. THE Weather_Tool SHALL `tools/weather_tool.py`에 위치하며 `@tool` 데코레이터로 정의된 `weather(city, forecast_days)` 함수를 제공한다.
2. WHEN `forecast_days`가 1 미만이거나 7 초과일 때, THE Weather_Tool SHALL `{"error": "forecast_days must be between 1 and 7"}` 딕셔너리를 반환한다.
3. WHEN 유효한 `city`와 `forecast_days`가 제공될 때, THE Weather_Tool SHALL `city`, `forecast_days`, `forecast` 리스트, `note` 키를 포함한 딕셔너리를 반환한다.
4. THE Weather_Tool SHALL `forecast` 리스트의 각 항목에 `date`, `condition`, `temp_high`, `temp_low`, `humidity` 키를 포함한다.
5. THE Weather_Tool SHALL 시뮬레이션 데이터를 사용하며 실제 외부 API를 호출하지 않는다.

---

### Requirement 8: Complaint Classifier Tool 유지 및 패키지 통합

**User Story:** As a 개발자, I want Complaint Classifier Tool이 재구성된 `tools/` 패키지에서 동일하게 동작하기를, so that 기존 분류 기능을 유지하면서 구조적 일관성을 확보할 수 있다.

#### Acceptance Criteria

1. THE Complaint_Classifier_Tool SHALL `tools/complaint_classifier_tool.py`에 위치하며 `@tool` 데코레이터로 정의된 `classify_complaint(complaint_text)` 함수를 제공한다.
2. WHEN 빈 문자열 또는 공백만 포함된 `complaint_text`가 입력될 때, THE Complaint_Classifier_Tool SHALL `category`가 `"기타"`이고 `confidence`가 `0.0`인 딕셔너리를 반환한다.
3. WHEN 키워드가 일치하지 않는 `complaint_text`가 입력될 때, THE Complaint_Classifier_Tool SHALL `category`가 `"기타"`이고 `confidence`가 `1.0`인 딕셔너리를 반환한다.
4. WHEN 유효한 `complaint_text`가 입력될 때, THE Complaint_Classifier_Tool SHALL `category`, `confidence`, `matched_keywords`, `complaint_text` 키를 포함한 딕셔너리를 반환한다.
5. THE Complaint_Classifier_Tool SHALL 교통, 환경, 복지, 기타 중 하나의 카테고리를 반환한다.
6. THE Complaint_Classifier_Tool SHALL 한국어와 영어 키워드를 모두 지원한다.

---

### Requirement 9: 테스트 코드 구성 (`tests/`)

**User Story:** As a 개발자, I want 각 도구와 유틸리티에 대한 테스트 코드를 `tests/` 폴더에서 관리하기를, so that 코드 변경 시 기능 회귀를 빠르게 감지할 수 있다.

#### Acceptance Criteria

1. THE Project_Root SHALL `tests/` 디렉터리에 `test_weather_tool.py`, `test_complaint_classifier_tool.py`, `test_utils.py`를 포함한다.
2. THE Project_Root SHALL `tests/__init__.py`를 포함하여 테스트 디렉터리를 패키지로 인식하게 한다.
3. WHEN `test_weather_tool.py`의 테스트가 실행될 때, THE Project_Root SHALL Weather_Tool의 정상 케이스, 경계값(forecast_days=1, 7), 오류 케이스(범위 초과)를 검증한다.
4. WHEN `test_complaint_classifier_tool.py`의 테스트가 실행될 때, THE Project_Root SHALL 교통/환경/복지 카테고리 분류, 빈 입력, 키워드 미일치 케이스를 검증한다.
5. WHEN `test_utils.py`의 테스트가 실행될 때, THE Project_Root SHALL 환경변수 로딩 함수와 BedrockModel 팩토리 함수의 기본값 동작을 검증한다.
6. THE Project_Root SHALL `pytest`를 테스트 프레임워크로 사용한다.

---

### Requirement 10: 의존성 및 실행 환경 문서화

**User Story:** As a 워크샵 참가자, I want 프로젝트 의존성과 실행 방법이 명확히 문서화되기를, so that 환경 설정 없이 빠르게 각 에이전트를 실행할 수 있다.

#### Acceptance Criteria

1. THE Project_Root SHALL `requirements.txt`에 `strands-agents==1.37.0`, `strands-agents-tools==0.5.1`, `python-dotenv==1.2.2`, `pytest>=8.0.0` 의존성을 명시한다.
2. THE Project_Root SHALL `README.md`에 재구성된 디렉터리 구조를 트리 형태로 문서화한다.
3. THE Project_Root SHALL `README.md`에 각 에이전트의 실행 명령어를 포함한다.
4. THE Project_Root SHALL `README.md`에 `workshop/.env` 환경변수 설정 방법을 포함한다.
5. WHERE MCP_Agent가 사용될 때, THE Project_Root SHALL `README.md`에 `uvx` 설치 요구사항을 명시한다.
