from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, ForeignKey, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from pgvector.sqlalchemy import Vector
import enum

Base = declarative_base()

class TestType(str, enum.Enum):
    MANUAL = "manual"
    AUTOMATED_TS = "automated_ts"
    AUTOMATED_BDD = "automated_bdd"

class TestStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"

class DocumentType(str, enum.Enum):
    DOM = "dom"
    FIGMA = "figma"
    TESTCASE = "testcase"
    STORY = "story"
    SELECTOR = "selector"

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text, nullable=True)
    app_url = Column(String, nullable=True)
    credentials = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    tests = relationship("Test", back_populates="project")
    runs = relationship("TestRun", back_populates="project")
    documents = relationship("Document", back_populates="project")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    type = Column(Enum(DocumentType))
    text = Column(Text)
    meta_data = Column(JSON)
    embedding = Column(Vector(1536))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="documents")

class Selector(Base):
    __tablename__ = "selectors"
    
    id = Column(Integer, primary_key=True, index=True)
    element_key = Column(String, index=True)
    page_url = Column(String)
    candidates = Column(JSON)
    stability_score = Column(Float, default=0.0)
    last_success_at = Column(DateTime, nullable=True)
    embedding = Column(Vector(1536))
    meta_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Test(Base):
    __tablename__ = "tests"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    type = Column(Enum(TestType))
    priority = Column(String, nullable=True)
    gherkin_text = Column(Text, nullable=True)
    steps = Column(JSON)
    jira_key = Column(String, nullable=True, index=True)
    xray_id = Column(String, nullable=True)
    embedding = Column(Vector(1536))
    meta_data = Column(JSON)
    script_path = Column(String, nullable=True)
    pom_classes = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    project = relationship("Project", back_populates="tests")
    runs = relationship("TestRunStep", back_populates="test")
    traceability = relationship("Traceability", back_populates="test")

class TestRun(Base):
    __tablename__ = "test_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    status = Column(Enum(TestStatus))
    env = Column(JSON)
    summary = Column(JSON)
    artifacts_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="runs")
    steps = relationship("TestRunStep", back_populates="run")

class TestRunStep(Base):
    __tablename__ = "test_run_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("test_runs.id"))
    test_id = Column(Integer, ForeignKey("tests.id"))
    status = Column(Enum(TestStatus))
    duration_ms = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    artifacts = Column(JSON)
    healed_selectors = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    run = relationship("TestRun", back_populates="steps")
    test = relationship("Test", back_populates="runs")

class Traceability(Base):
    __tablename__ = "traceability"
    
    id = Column(Integer, primary_key=True, index=True)
    requirement_key = Column(String, index=True)
    test_id = Column(Integer, ForeignKey("tests.id"))
    status = Column(Enum(TestStatus), nullable=True)
    last_run_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    test = relationship("Test", back_populates="traceability")

class PageObject(Base):
    __tablename__ = "page_objects"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    page_name = Column(String, index=True)
    page_url = Column(String)
    class_code = Column(Text)
    selectors = Column(JSON)
    methods = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
