from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class TestTypeEnum(str, Enum):
    MANUAL = "manual"
    AUTOMATED_TS = "automated_ts"
    AUTOMATED_BDD = "automated_bdd"

class TestStatusEnum(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"

class TestDomain(str, Enum):
    ECOMMERCE = "ecommerce"
    BANKING = "banking"
    HEALTHCARE = "healthcare"
    SOCIAL_MEDIA = "social_media"
    GENERAL = "general"

class TestCategory(str, Enum):
    SMOKE = "smoke"
    REGRESSION = "regression"
    ACCESSIBILITY = "accessibility"
    NEGATIVE = "negative"
    BOUNDARY = "boundary"
    INTEGRATION = "integration"

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    app_url: Optional[str] = None
    credentials: Optional[Dict[str, Any]] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    app_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TestGenerationRequest(BaseModel):
    project_id: int
    app_url: str
    credentials: Optional[Dict[str, str]] = None
    user_stories: Optional[List[str]] = None
    jira_keys: Optional[List[str]] = None
    domain: TestDomain = TestDomain.GENERAL
    num_testcases: int = Field(default=5, ge=1, le=50)
    test_types: List[TestCategory] = Field(default=[TestCategory.SMOKE, TestCategory.REGRESSION])
    figma_url: Optional[str] = None

class TestStep(BaseModel):
    step_number: int
    action: str
    expected_result: str
    data: Optional[Dict[str, Any]] = None

class TestCaseSchema(BaseModel):
    title: str
    description: str
    priority: str
    preconditions: Optional[str] = None
    steps: List[TestStep]
    tags: List[str] = []
    test_data: Optional[Dict[str, Any]] = None

class TestResponse(BaseModel):
    id: int
    project_id: int
    title: str
    description: Optional[str]
    type: TestTypeEnum
    priority: Optional[str]
    jira_key: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class ScriptGenerationRequest(BaseModel):
    project_id: int
    test_ids: List[int]
    generate_bdd: bool = True
    generate_typescript: bool = True

class ScriptGenerationResponse(BaseModel):
    test_id: int
    typescript_path: Optional[str]
    bdd_feature_path: Optional[str]
    bdd_steps_path: Optional[str]
    pom_classes: List[str]

class TestExecutionRequest(BaseModel):
    project_id: int
    test_ids: List[int]
    environment: Dict[str, Any]
    run_bdd: bool = True
    run_typescript: bool = True

class TestExecutionResponse(BaseModel):
    run_id: int
    status: TestStatusEnum
    started_at: datetime

    class Config:
        from_attributes = True

class TestRunStepResponse(BaseModel):
    id: int
    test_id: int
    status: TestStatusEnum
    duration_ms: Optional[int]
    error: Optional[str]
    artifacts: Dict[str, Any]
    healed_selectors: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True

class TestRunResponse(BaseModel):
    id: int
    project_id: int
    started_at: datetime
    completed_at: Optional[datetime]
    status: TestStatusEnum
    summary: Dict[str, Any]
    steps: List[TestRunStepResponse]

    class Config:
        from_attributes = True

class JiraIntegrationRequest(BaseModel):
    project_id: int
    jira_project_key: str
    pull_stories: bool = True
    push_testcases: bool = True
    test_ids: Optional[List[int]] = None

class JiraStoryResponse(BaseModel):
    key: str
    summary: str
    description: str
    acceptance_criteria: Optional[str]
    story_points: Optional[int]

class TraceabilityMatrixRequest(BaseModel):
    project_id: int
    jira_project_key: Optional[str] = None

class TraceabilityItem(BaseModel):
    requirement_key: str
    requirement_summary: str
    test_id: int
    test_title: str
    test_type: TestTypeEnum
    status: Optional[TestStatusEnum]
    last_run_date: Optional[datetime]

class TraceabilityMatrixResponse(BaseModel):
    project_id: int
    items: List[TraceabilityItem]
    coverage_percentage: float
    total_requirements: int
    total_tests: int

class SelectorHealingRequest(BaseModel):
    element_key: str
    page_url: str
    failure_context: Dict[str, Any]

class SelectorCandidate(BaseModel):
    selector: str
    type: str
    confidence: float

class SelectorHealingResponse(BaseModel):
    element_key: str
    original_selector: str
    healed_selector: str
    candidates: List[SelectorCandidate]
    confidence: float

class DashboardStats(BaseModel):
    total_tests: int
    total_runs: int
    pass_rate: float
    avg_duration_ms: float
    flaky_tests: int
    healing_events: int
    coverage_percentage: float

class HealthCheckResponse(BaseModel):
    status: str
    database: str
    redis: str
    version: str
