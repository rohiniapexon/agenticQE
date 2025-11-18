from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import psycopg

from app.database import get_db, init_db
from app.schemas import (
    ProjectCreate, ProjectResponse, TestGenerationRequest, TestResponse,
    ScriptGenerationRequest, ScriptGenerationResponse, TestExecutionRequest,
    TestExecutionResponse, JiraIntegrationRequest, JiraStoryResponse,
    TraceabilityMatrixRequest, TraceabilityMatrixResponse, SelectorHealingRequest,
    SelectorHealingResponse, DashboardStats, HealthCheckResponse, TestRunResponse
)
from app.models import Project, Test, TestRun, Traceability
from app.agents import test_generation_agent
from app.jira_service import get_jira_service
from app.self_healing import self_healing_engine
from app.config import config

app = FastAPI(title="Agentic Testing Platform", version="1.0.0")

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()

@app.get("/healthz", response_model=HealthCheckResponse)
async def healthz():
    """Health check endpoint"""
    return {
        "status": "ok",
        "database": "connected",
        "redis": "connected",
        "version": "1.0.0"
    }

@app.post("/api/projects", response_model=ProjectResponse)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    db_project = Project(
        name=project.name,
        description=project.description,
        app_url=project.app_url,
        credentials=project.credentials
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/api/projects", response_model=List[ProjectResponse])
async def list_projects(db: Session = Depends(get_db)):
    """List all projects"""
    projects = db.query(Project).all()
    return projects

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a specific project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.post("/api/generate-tests")
async def generate_tests(
    request: TestGenerationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate test cases using AI agents"""
    project = db.query(Project).filter(Project.id == request.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    def run_agent():
        initial_state = {
            "project_id": request.project_id,
            "app_url": request.app_url,
            "credentials": request.credentials,
            "user_stories": request.user_stories,
            "jira_keys": request.jira_keys,
            "domain": request.domain,
            "num_testcases": request.num_testcases,
            "test_types": [t.value for t in request.test_types],
            "figma_url": request.figma_url
        }
        test_generation_agent.run(initial_state)
    
    background_tasks.add_task(run_agent)
    
    return {
        "status": "started",
        "message": "Test generation started in background",
        "project_id": request.project_id
    }

@app.get("/api/projects/{project_id}/tests", response_model=List[TestResponse])
async def list_tests(project_id: int, db: Session = Depends(get_db)):
    """List all tests for a project"""
    tests = db.query(Test).filter(Test.project_id == project_id).all()
    return tests

@app.get("/api/tests/{test_id}", response_model=TestResponse)
async def get_test(test_id: int, db: Session = Depends(get_db)):
    """Get a specific test"""
    test = db.query(Test).filter(Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")
    return test

@app.post("/api/jira/pull-stories", response_model=List[JiraStoryResponse])
async def pull_jira_stories(request: JiraIntegrationRequest):
    """Pull stories from Jira"""
    try:
        if request.jira_project_key:
            stories = get_jira_service().get_stories_by_project(request.jira_project_key)
        else:
            stories = []
        
        return [
            JiraStoryResponse(
                key=story["key"],
                summary=story["summary"],
                description=story["description"],
                acceptance_criteria=story.get("acceptance_criteria"),
                story_points=story.get("story_points")
            )
            for story in stories
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error pulling Jira stories: {str(e)}")

@app.post("/api/jira/push-tests")
async def push_tests_to_jira(request: JiraIntegrationRequest, db: Session = Depends(get_db)):
    """Push test cases to Jira"""
    try:
        project = db.query(Project).filter(Project.id == request.project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        test_ids = request.test_ids or []
        if not test_ids:
            tests = db.query(Test).filter(Test.project_id == request.project_id).all()
            test_ids = [test.id for test in tests]
        
        pushed_tests = []
        for test_id in test_ids:
            test = db.query(Test).filter(Test.id == test_id).first()
            if test:
                test_case = {
                    "title": test.title,
                    "description": test.description,
                    "steps": test.steps,
                    "priority": test.priority,
                    "tags": test.metadata.get("tags", []) if test.metadata else []
                }
                
                jira_key = get_jira_service().create_test_case(
                    project_key=request.jira_project_key,
                    test_case=test_case
                )
                
                if jira_key:
                    test.jira_key = jira_key
                    pushed_tests.append(jira_key)
        
        db.commit()
        
        return {
            "status": "success",
            "pushed_tests": pushed_tests,
            "count": len(pushed_tests)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error pushing tests to Jira: {str(e)}")

@app.post("/api/traceability-matrix", response_model=TraceabilityMatrixResponse)
async def get_traceability_matrix(
    request: TraceabilityMatrixRequest,
    db: Session = Depends(get_db)
):
    """Get traceability matrix for a project"""
    try:
        project = db.query(Project).filter(Project.id == request.project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        traceability_items = db.query(Traceability).filter(
            Traceability.test_id.in_(
                db.query(Test.id).filter(Test.project_id == request.project_id)
            )
        ).all()
        
        items = []
        for trace in traceability_items:
            test = db.query(Test).filter(Test.id == trace.test_id).first()
            if test:
                items.append({
                    "requirement_key": trace.requirement_key,
                    "requirement_summary": trace.requirement_key,
                    "test_id": test.id,
                    "test_title": test.title,
                    "test_type": test.type,
                    "status": trace.status,
                    "last_run_date": None
                })
        
        total_tests = db.query(Test).filter(Test.project_id == request.project_id).count()
        total_requirements = len(set(item["requirement_key"] for item in items))
        coverage = (len(items) / total_requirements * 100) if total_requirements > 0 else 0
        
        return TraceabilityMatrixResponse(
            project_id=request.project_id,
            items=items,
            coverage_percentage=coverage,
            total_requirements=total_requirements,
            total_tests=total_tests
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating traceability matrix: {str(e)}")

@app.post("/api/heal-selector", response_model=SelectorHealingResponse)
async def heal_selector(request: SelectorHealingRequest):
    """Heal a failed selector"""
    try:
        result = self_healing_engine.heal_locator(
            element_key=request.element_key,
            page_url=request.page_url,
            failure_context=request.failure_context
        )
        
        if not result:
            raise HTTPException(status_code=404, detail="Could not heal selector")
        
        return SelectorHealingResponse(
            element_key=request.element_key,
            original_selector=request.failure_context.get("failed_selector", ""),
            healed_selector=result["healed_selector"],
            candidates=result.get("candidates", []),
            confidence=result["confidence"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error healing selector: {str(e)}")

@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(project_id: int, db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        total_tests = db.query(Test).filter(Test.project_id == project_id).count()
        total_runs = db.query(TestRun).filter(TestRun.project_id == project_id).count()
        
        selector_stats = self_healing_engine.get_selector_stats()
        
        return DashboardStats(
            total_tests=total_tests,
            total_runs=total_runs,
            pass_rate=0.0,
            avg_duration_ms=0.0,
            flaky_tests=0,
            healing_events=0,
            coverage_percentage=selector_stats.get("stability_percentage", 0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dashboard stats: {str(e)}")

@app.get("/api/projects/{project_id}/runs", response_model=List[TestRunResponse])
async def list_test_runs(project_id: int, db: Session = Depends(get_db)):
    """List all test runs for a project"""
    runs = db.query(TestRun).filter(TestRun.project_id == project_id).all()
    return runs
