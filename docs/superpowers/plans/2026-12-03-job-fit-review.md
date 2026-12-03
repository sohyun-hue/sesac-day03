# 채용 공고·자기소개서 연결 분석 앱 구현 계획

> **구현 에이전트 안내:** 각 작업을 순서대로 수행한다. 계획의 체크박스를 작업 진행에 사용한다.

**목표:** Streamlit에서 공고 하나와 자기소개서 문단 하나를 단계별로 분석해 근거를 연결하고, 빠진 근거에 대한 질문과 답변을 바탕으로 문단을 다듬는다.

**구조:** `resume/app.py`가 Streamlit 화면을 맡고, `resume/analysis.py`가 Upstage 요청과 AI 분석을 맡으며, `resume/workflow.py`가 결과 수정·제외 및 보완 대상 선별 같은 순수 상태 처리를 맡는다. 분석 결과와 사용자의 수정은 `st.session_state`에만 두며, 별도의 파일이나 데이터베이스에 저장하지 않는다.

**기술:** Python, Streamlit, `requests`, `python-dotenv`, 표준 라이브러리 `json`과 `dataclasses`. 저장소의 기존 챗봇과 같은 Upstage Chat Completions API와 `solar-mini-4` 모델을 사용한다.

**설계:** [2026-12-03-job-fit-review-design.md](../specs/2026-12-03-job-fit-review-design.md)

## 전역 제약

- 앱은 Streamlit으로 구현하고 `resume/` 폴더에 둔다.
- 공고 하나와 자기소개서 문단 하나를 입력받는다.
- Upstage API 키는 `.env`의 `UPSTAGE_API_KEY`에서 읽고 소스 파일에 기록하지 않는다.
- 공고, 자기소개서 문단, 보완 답변은 분석을 위해 Upstage로 전송한다.
- 앱에서 입력·분석 결과를 파일이나 데이터베이스에 저장하지 않는다.
- 결과와 제품 문구는 한국어로 제공한다.
- 요구사항 연결은 `직접 연결됨`, `일부 연결됨`, `근거를 찾지 못함` 세 값으로 표현한다.
- 근거 문장은 원문 인용으로 표시하고, 사용자가 연결을 수정하거나 제외할 수 있다.
- 다듬은 문단에는 사용자가 제공한 사실만 반영하고, 원래 말투와 핵심 의미를 최대한 유지한다.
- 실행은 `uv run --with streamlit --with requests --with python-dotenv streamlit run resume/app.py`를 사용해 저장소 환경에 의존성을 영구 추가하지 않는다.

## 검토 초점

- 공고나 문단이 비었거나 공백뿐이면 안내하고 API 요청을 보내지 않는다. (Task 3 수동 확인)
- 공고의 표현과 문단의 표현이 다르더라도 의미상 이어지면 연결하고, 인용은 각 원문에서 실제로 찾아지는 문구만 허용한다. (Task 1 단위 테스트)
- 근거가 없는 접목 가능 요구사항은 목록에서 빠지지 않고 `근거를 찾지 못함`과 맞춤 질문으로 표시한다. (Task 1·2 테스트)
- API 오류, 잘못된 JSON, 예상하지 못한 응답은 키나 스택 트레이스를 노출하지 않고 다시 시도할 수 있는 안내로 보여준다. (Task 1 단위 테스트, Task 3 수동 확인)
- 사용자가 결과를 수정하거나 제외하면 이후 보완 질문과 최종 문단에 제외된 연결을 사용하지 않는다. (Task 3 테스트)

---

### Task 1: Upstage 응답과 요구사항 연결 분석

**파일:**
- 생성: `resume/analysis.py`
- 생성: `resume/test_analysis.py`

**인터페이스:**
- 생성: `FitItem` 데이터 클래스. 필드: `requirement: str`, `status: str`, `job_quote: str`, `evidence_quote: str`, `rationale: str`.
- 생성: `parse_fit_response(raw: str, job_post: str, paragraph: str) -> list[FitItem]`.
- 생성: `analyze_fit(job_post: str, paragraph: str, api_key: str) -> list[FitItem]`.
- 내부 API 함수: `chat_completion(messages: list[dict[str, str]], api_key: str) -> str`.

- [ ] **1단계: 응답 파싱 테스트 작성** — `test_parse_fit_response_keeps_three_statuses`, `test_parse_fit_response_keeps_missing_evidence`, `test_parse_fit_response_rejects_quote_not_in_source`, `test_parse_fit_response_rejects_invalid_json`을 만든다. `job_quote`는 공고 원문, `evidence_quote`는 문단 원문에 실제 포함되어야 하며, 근거 없음 상태는 빈 근거 인용을 받는다.
- [ ] **2단계: 실패 확인** — `uv run --with streamlit --with requests --with python-dotenv python -m unittest resume.test_analysis -v`를 실행하고 아직 구현되지 않은 파서 때문에 실패하는지 확인한다.
- [ ] **3단계: 파서와 데이터 형식 구현** — `json`과 `dataclasses`만 사용하고, 허용되지 않은 상태값과 원문에 없는 인용은 오류로 처리한다. 근거 없는 항목은 빈 `evidence_quote`를 허용한다.
- [ ] **4단계: Upstage 호출 및 분석 프롬프트 구현** — 기존 `interview/chat.py`와 같은 URL `https://api.upstage.ai/v1/chat/completions`, 모델 `solar-mini-4`, `requests.post`와 60초 제한을 사용한다. 모델 지침은 자기소개서에 접목해 볼 만한 공고 요구사항을 고르고, 증거가 없더라도 항목을 남기며, 공고·자기소개서의 원문 근거와 세 단계 상태를 반환하도록 한다. `analyze_fit`은 API 응답을 `parse_fit_response`에 넘긴다.
- [ ] **5단계: 분석 테스트 통과 확인** — HTTP 호출을 대체한 테스트로 요청의 모델과 입력 내용, 인용 검증, 잘못된 JSON, HTTP 오류 처리를 확인한다. API 키나 네트워크 없이 테스트가 끝나야 한다.

### Task 2: 보완 질문과 사실에 근거한 문단 다듬기

**파일:**
- 수정: `resume/analysis.py`
- 수정: `resume/test_analysis.py`

**인터페이스:**
- 소비: `FitItem`, `chat_completion`.
- 생성: `GapQuestion` 데이터 클래스. 필드: `requirement: str`, `question: str`, `hint: str`.
- 생성: `generate_gap_questions(job_post: str, paragraph: str, gaps: list[FitItem], api_key: str) -> list[GapQuestion]`.
- 생성: `rewrite_paragraph(job_post: str, original_paragraph: str, items: list[FitItem], answers: dict[str, str], api_key: str) -> str`.

- [ ] **1단계: 보완 질문과 재작성 테스트 작성** — `test_generate_gap_questions_uses_only_missing_items`, `test_rewrite_paragraph_uses_selected_items_and_nonempty_answers`, `test_rewrite_prompt_forbids_new_facts_and_preserves_voice`를 만든다. 프롬프트는 사용자가 제공하지 않은 경험·수치·성과를 만들지 말 것과 원래 말투·핵심 의미를 유지할 지침을 포함한다.
- [ ] **2단계: 실패 확인** — `uv run --with streamlit --with requests --with python-dotenv python -m unittest resume.test_analysis -v` 실행 후 새 함수가 없어 테스트가 실패하는지 확인한다.
- [ ] **3단계: 질문 생성 구현** — 전달받은 근거 없음 항목별로 실제 경험을 떠올리도록 하는 한국어 질문과 짧은 힌트를 만든다.
- [ ] **4단계: 문단 다듬기 구현** — 원문, 사용자가 수정·확정한 연결 항목, 사용자의 답변만 모델에 전달하고, 추가 사실을 만들지 않으며 연결이 자연스럽게 드러나는 한국어 문단 하나를 받는다. 보완 답변이 없어도 기존 근거를 바탕으로 다듬을 수 있게 한다.
- [ ] **5단계: 테스트 통과 확인** — 질문 수와 대상, 답변 전달, 원문 유지 지침, 빈 답변 제외, 잘못된 모델 응답을 검사한다. 외부 API는 호출하지 않는다.

### Task 3: 단계별 Streamlit 화면과 수정 가능한 결과

**파일:**
- 생성: `resume/app.py`
- 생성: `resume/workflow.py`
- 생성: `resume/test_workflow.py`

**인터페이스:**
- 소비: `FitItem`, `GapQuestion`, `analyze_fit`, `generate_gap_questions`, `rewrite_paragraph`.
- 생성: `active_gaps(items: list[FitItem]) -> list[FitItem]`.
- 생성: `update_fit_item(items: list[FitItem], index: int, status: str, evidence_quote: str, paragraph: str, excluded: bool) -> list[FitItem]`. 상태를 허용된 세 값으로 제한하고, 비어 있지 않은 근거 인용이 문단 원문에 포함되는지 검사한다.
- 생성: `answers_for_gaps(answers: dict[str, str], gaps: list[FitItem]) -> dict[str, str]`.
- `FitItem`에 `excluded: bool = False`를 추가한다.
- 세션 키: `job_post`, `original_paragraph`, `fit_items`, `gap_answers`, `rewritten_paragraph`, `step`.
- 상태 전이: `input` → `review` → `questions` → `result`.

- [ ] **1단계: 상태 처리 테스트 작성** — `test_active_gaps_returns_only_nonexcluded_missing_items`, `test_update_fit_item_rejects_quote_outside_paragraph`, `test_answers_for_gaps_omits_excluded_items`를 만든다. 수정·제외 뒤 보완 질문 대상이 갱신되고 제외된 요구사항은 최종 문단 입력에서 빠지는지 확인한다.
- [ ] **2단계: 실패 확인** — `uv run --with streamlit --with requests --with python-dotenv python -m unittest resume.test_workflow -v` 실행 후 새 상태 처리 함수가 없어 실패하는지 확인한다.
- [ ] **3단계: 단계별 UI 구현** — 입력 화면, 연결 검토 화면, 보완 질문·답변 화면, 다듬은 결과 화면을 순서대로 구성한다. 요구사항과 원문 인용을 나란히 표시하고, 각 항목의 상태·근거 문구를 수정하거나 항목을 제외할 수 있게 한다. 근거 없음 항목이 없으면 질문 화면을 건너뛰고 연결 검토 결과를 바탕으로 바로 다듬을 수 있게 한다.
- [ ] **4단계: 빈 입력과 오류 상태 연결** — 빈 공고·문단은 API 호출 없이 안내한다. `.env`에 `UPSTAGE_API_KEY`가 없거나 API·응답에 문제가 생기면 키와 원문 입력을 노출하지 않고 사용자가 재시도할 수 있게 한다.
- [ ] **5단계: 세션 저장 원칙 확인** — Streamlit 세션 안에서만 입력과 결과를 유지하고 파일·DB 기록 코드를 추가하지 않는다. 새 세션에서는 이전 입력이 다시 나타나지 않게 한다.
- [ ] **6단계: 상태 처리 테스트 통과** — `uv run --with streamlit --with requests --with python-dotenv python -m unittest resume.test_workflow -v`를 실행하고 통과를 확인한다.

### Task 4: 앱 흐름 수동 확인

**파일:**
- 확인: `resume/app.py`, `resume/analysis.py`
- 선택적 문서 수정: `README.md`의 앱 실행 안내

- [ ] **1단계: 실행** — `uv run --with streamlit --with requests --with python-dotenv streamlit run resume/app.py`를 실행하고 앱이 열린다.
- [ ] **2단계: 정상 흐름 확인** — 임의의 공고와 문단을 사용해 연결 결과, 원문 인용, 수정·제외, 보완 질문, 답변 반영 문단이 차례로 보이는지 확인한다.
- [ ] **3단계: 근거 없음과 입력 오류 확인** — 근거가 없는 항목이 남고 질문을 받는지, 빈 공고·문단이 안내되는지 확인한다.
- [ ] **4단계: API 실패 확인** — 잘못된 키 또는 네트워크 실패에서 앱이 멈추지 않고 다시 시도할 수 있는 안내를 보이는지 확인한다.
- [ ] **5단계: 저장 여부 확인** — 앱을 새 세션으로 열어 이전 입력과 결과가 남지 않는지 확인하고 `.env`가 Git에 추가되지 않았는지 확인한다.
- [ ] **6단계: 실행 안내 반영** — 필요하면 README의 앱 목록에 `resume/app.py`와 실행 명령을 한 줄 추가한다.
