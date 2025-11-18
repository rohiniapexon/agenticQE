from typing import TypedDict, List, Dict, Any, Optional, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
import json
from app.azure_openai import azure_openai_service
from app.jira_service import get_jira_service
from app.database import get_db_context
from app.models import Test, Document, PageObject, TestType
from sqlalchemy.orm import Session

class AgentState(TypedDict):
    project_id: int
    app_url: str
    credentials: Optional[Dict[str, str]]
    user_stories: Optional[List[str]]
    jira_keys: Optional[List[str]]
    domain: str
    num_testcases: int
    test_types: List[str]
    figma_url: Optional[str]
    
    app_context: Optional[Dict[str, Any]]
    jira_stories: Optional[List[Dict[str, Any]]]
    test_cases: Optional[List[Dict[str, Any]]]
    generated_tests: Optional[List[int]]
    pom_classes: Optional[List[str]]
    typescript_scripts: Optional[List[str]]
    bdd_scripts: Optional[List[str]]
    
    current_step: str
    errors: List[str]
    status: str

class TestGenerationAgent:
    """Agent for orchestrating test generation workflow"""
    
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        workflow = StateGraph(AgentState)
        
        workflow.add_node("fetch_jira_stories", self.fetch_jira_stories)
        workflow.add_node("crawl_application", self.crawl_application)
        workflow.add_node("generate_test_cases", self.generate_test_cases)
        workflow.add_node("save_test_cases", self.save_test_cases)
        workflow.add_node("generate_pom", self.generate_pom)
        workflow.add_node("generate_typescript", self.generate_typescript)
        workflow.add_node("generate_bdd", self.generate_bdd)
        workflow.add_node("push_to_jira", self.push_to_jira)
        
        workflow.set_entry_point("fetch_jira_stories")
        
        workflow.add_edge("fetch_jira_stories", "crawl_application")
        workflow.add_edge("crawl_application", "generate_test_cases")
        workflow.add_edge("generate_test_cases", "save_test_cases")
        workflow.add_edge("save_test_cases", "generate_pom")
        workflow.add_edge("generate_pom", "generate_typescript")
        workflow.add_edge("generate_typescript", "generate_bdd")
        workflow.add_edge("generate_bdd", "push_to_jira")
        workflow.add_edge("push_to_jira", END)
        
        return workflow.compile()
    
    def fetch_jira_stories(self, state: AgentState) -> AgentState:
        """Fetch stories from Jira"""
        print("Agent: Fetching Jira stories...")
        state["current_step"] = "fetch_jira_stories"
        
        try:
            jira_stories = []
            
            if state.get("jira_keys"):
                jira_stories = get_jira_service().get_stories_by_keys(state["jira_keys"])
            
            state["jira_stories"] = jira_stories
            
            if not state.get("user_stories"):
                state["user_stories"] = [
                    f"{story['summary']}\n\n{story['description']}"
                    for story in jira_stories
                ]
            
            print(f"Fetched {len(jira_stories)} stories from Jira")
        except Exception as e:
            error_msg = f"Error fetching Jira stories: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    def crawl_application(self, state: AgentState) -> AgentState:
        """Crawl application to extract context"""
        print("Agent: Crawling application...")
        state["current_step"] = "crawl_application"
        
        try:
            from playwright.sync_api import sync_playwright
            
            app_context = {
                "url": state["app_url"],
                "elements": [],
                "structure": {},
                "pages": []
            }
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context()
                page = context.new_page()
                
                credentials = state.get("credentials", {})
                
                page.goto(state["app_url"])
                page.wait_for_load_state("networkidle")
                
                if credentials.get("username") and credentials.get("password"):
                    try:
                        page.fill('input[type="email"], input[name="username"], input[name="email"]', 
                                 credentials["username"])
                        page.fill('input[type="password"], input[name="password"]', 
                                 credentials["password"])
                        page.click('button[type="submit"], button:has-text("Login"), button:has-text("Sign in")')
                        page.wait_for_load_state("networkidle")
                    except Exception as e:
                        print(f"Login attempt failed: {e}")
                
                elements = page.evaluate("""() => {
                    const elements = [];
                    const allElements = document.querySelectorAll('button, a, input, select, textarea, [role="button"]');
                    
                    allElements.forEach((el, idx) => {
                        if (el.offsetParent !== null) {
                            elements.push({
                                tag: el.tagName.toLowerCase(),
                                type: el.type || '',
                                text: el.innerText?.substring(0, 100) || '',
                                id: el.id || '',
                                name: el.name || '',
                                role: el.getAttribute('role') || '',
                                ariaLabel: el.getAttribute('aria-label') || '',
                                placeholder: el.placeholder || '',
                                className: el.className || ''
                            });
                        }
                    });
                    
                    return elements;
                }""")
                
                app_context["elements"] = elements
                app_context["title"] = page.title()
                app_context["url"] = page.url
                
                links = page.evaluate("""() => {
                    return Array.from(document.querySelectorAll('a[href]'))
                        .map(a => a.href)
                        .filter(href => href.startsWith(window.location.origin))
                        .slice(0, 10);
                }""")
                
                app_context["pages"] = links
                
                browser.close()
            
            state["app_context"] = app_context
            
            with get_db_context() as db:
                embedding = azure_openai_service.get_embedding(json.dumps(app_context))
                
                doc = Document(
                    project_id=state["project_id"],
                    type="dom",
                    text=json.dumps(app_context),
                    metadata={"url": state["app_url"]},
                    embedding=embedding
                )
                db.add(doc)
            
            print(f"Crawled application: found {len(elements)} elements")
        except Exception as e:
            error_msg = f"Error crawling application: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["app_context"] = {
                "url": state["app_url"],
                "elements": [],
                "structure": {}
            }
        
        return state
    
    def generate_test_cases(self, state: AgentState) -> AgentState:
        """Generate test cases using AI"""
        print("Agent: Generating test cases...")
        state["current_step"] = "generate_test_cases"
        
        try:
            all_test_cases = []
            
            user_stories = state.get("user_stories", [])
            if not user_stories:
                user_stories = ["General application testing"]
            
            for story in user_stories:
                test_cases = azure_openai_service.generate_test_cases(
                    user_story=story,
                    app_context=state.get("app_context", {}),
                    domain=state["domain"],
                    num_cases=state["num_testcases"],
                    test_types=state["test_types"]
                )
                all_test_cases.extend(test_cases)
            
            state["test_cases"] = all_test_cases
            print(f"Generated {len(all_test_cases)} test cases")
        except Exception as e:
            error_msg = f"Error generating test cases: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["test_cases"] = []
        
        return state
    
    def save_test_cases(self, state: AgentState) -> AgentState:
        """Save test cases to database"""
        print("Agent: Saving test cases to database...")
        state["current_step"] = "save_test_cases"
        
        try:
            generated_test_ids = []
            
            with get_db_context() as db:
                for test_case in state.get("test_cases", []):
                    embedding = azure_openai_service.get_embedding(
                        f"{test_case.get('title', '')} {test_case.get('description', '')}"
                    )
                    
                    test = Test(
                        project_id=state["project_id"],
                        title=test_case.get("title", ""),
                        description=test_case.get("description", ""),
                        type=TestType.MANUAL,
                        priority=test_case.get("priority", "Medium"),
                        steps=test_case.get("steps", []),
                        embedding=embedding,
                        metadata={
                            "tags": test_case.get("tags", []),
                            "test_data": test_case.get("test_data", {}),
                            "preconditions": test_case.get("preconditions", "")
                        }
                    )
                    db.add(test)
                    db.flush()
                    generated_test_ids.append(test.id)
            
            state["generated_tests"] = generated_test_ids
            print(f"Saved {len(generated_test_ids)} test cases")
        except Exception as e:
            error_msg = f"Error saving test cases: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["generated_tests"] = []
        
        return state
    
    def generate_pom(self, state: AgentState) -> AgentState:
        """Generate Page Object Model classes"""
        print("Agent: Generating POM classes...")
        state["current_step"] = "generate_pom"
        
        try:
            pom_classes = []
            app_context = state.get("app_context", {})
            
            page_name = "MainPage"
            page_url = app_context.get("url", "")
            elements = app_context.get("elements", [])
            
            pom_code = azure_openai_service.generate_pom_class(
                page_name=page_name,
                page_url=page_url,
                elements=elements
            )
            
            pom_classes.append(pom_code)
            
            with get_db_context() as db:
                pom = PageObject(
                    project_id=state["project_id"],
                    page_name=page_name,
                    page_url=page_url,
                    class_code=pom_code,
                    selectors={"elements": elements},
                    methods={}
                )
                db.add(pom)
            
            state["pom_classes"] = pom_classes
            print(f"Generated {len(pom_classes)} POM classes")
        except Exception as e:
            error_msg = f"Error generating POM: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["pom_classes"] = []
        
        return state
    
    def generate_typescript(self, state: AgentState) -> AgentState:
        """Generate TypeScript test scripts"""
        print("Agent: Generating TypeScript scripts...")
        state["current_step"] = "generate_typescript"
        
        try:
            typescript_scripts = []
            pom_classes = state.get("pom_classes", [])
            
            with get_db_context() as db:
                for test_id in state.get("generated_tests", []):
                    test = db.query(Test).filter(Test.id == test_id).first()
                    if test:
                        test_case = {
                            "title": test.title,
                            "description": test.description,
                            "steps": test.steps,
                            "priority": test.priority
                        }
                        
                        script = azure_openai_service.generate_playwright_script(
                            test_case=test_case,
                            pom_classes=pom_classes,
                            script_type="typescript"
                        )
                        
                        typescript_scripts.append(script)
                        
                        test.type = TestType.AUTOMATED_TS
                        test.script_path = f"tests/{test.title.replace(' ', '_').lower()}.spec.ts"
                        test.pom_classes = pom_classes
            
            state["typescript_scripts"] = typescript_scripts
            print(f"Generated {len(typescript_scripts)} TypeScript scripts")
        except Exception as e:
            error_msg = f"Error generating TypeScript scripts: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["typescript_scripts"] = []
        
        return state
    
    def generate_bdd(self, state: AgentState) -> AgentState:
        """Generate BDD/Gherkin test scripts"""
        print("Agent: Generating BDD scripts...")
        state["current_step"] = "generate_bdd"
        
        try:
            bdd_scripts = []
            pom_classes = state.get("pom_classes", [])
            
            with get_db_context() as db:
                for test_id in state.get("generated_tests", []):
                    test = db.query(Test).filter(Test.id == test_id).first()
                    if test:
                        test_case = {
                            "title": test.title,
                            "description": test.description,
                            "steps": test.steps,
                            "priority": test.priority
                        }
                        
                        feature = azure_openai_service.generate_bdd_feature(test_case)
                        step_defs = azure_openai_service.generate_step_definitions(
                            feature_file=feature,
                            pom_classes=pom_classes
                        )
                        
                        bdd_scripts.append({
                            "feature": feature,
                            "step_definitions": step_defs
                        })
                        
                        test.gherkin_text = feature
            
            state["bdd_scripts"] = bdd_scripts
            print(f"Generated {len(bdd_scripts)} BDD scripts")
        except Exception as e:
            error_msg = f"Error generating BDD scripts: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
            state["bdd_scripts"] = []
        
        return state
    
    def push_to_jira(self, state: AgentState) -> AgentState:
        """Push test cases to Jira"""
        print("Agent: Pushing test cases to Jira...")
        state["current_step"] = "push_to_jira"
        
        try:
            jira_stories = state.get("jira_stories", [])
            
            with get_db_context() as db:
                for test_id in state.get("generated_tests", []):
                    test = db.query(Test).filter(Test.id == test_id).first()
                    if test:
                        test_case = {
                            "title": test.title,
                            "description": test.description,
                            "steps": test.steps,
                            "priority": test.priority,
                            "tags": test.metadata.get("tags", []) if test.metadata else []
                        }
                        
                        story_key = jira_stories[0]["key"] if jira_stories else None
                        
                        if story_key:
                            project_key = story_key.split("-")[0]
                            jira_key = get_jira_service().create_test_case(
                                project_key=project_key,
                                test_case=test_case,
                                story_key=story_key
                            )
                            
                            if jira_key:
                                test.jira_key = jira_key
                                print(f"Created Jira test: {jira_key}")
            
            state["status"] = "completed"
            print("Successfully pushed test cases to Jira")
        except Exception as e:
            error_msg = f"Error pushing to Jira: {e}"
            print(error_msg)
            state["errors"].append(error_msg)
        
        return state
    
    def run(self, initial_state: Dict[str, Any]) -> AgentState:
        """Run the agent workflow"""
        state = AgentState(
            project_id=initial_state["project_id"],
            app_url=initial_state["app_url"],
            credentials=initial_state.get("credentials"),
            user_stories=initial_state.get("user_stories"),
            jira_keys=initial_state.get("jira_keys"),
            domain=initial_state.get("domain", "general"),
            num_testcases=initial_state.get("num_testcases", 5),
            test_types=initial_state.get("test_types", ["smoke", "regression"]),
            figma_url=initial_state.get("figma_url"),
            app_context=None,
            jira_stories=None,
            test_cases=None,
            generated_tests=None,
            pom_classes=None,
            typescript_scripts=None,
            bdd_scripts=None,
            current_step="",
            errors=[],
            status="running"
        )
        
        result = self.graph.invoke(state)
        return result

test_generation_agent = TestGenerationAgent()
