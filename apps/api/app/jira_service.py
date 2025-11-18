from jira import JIRA
from typing import List, Dict, Any, Optional
from app.config import config
import re
import logging

logger = logging.getLogger(__name__)

class JiraService:
    def __init__(self):
        self.jira_url = config.Jira.JiraUrl
        self.username = config.Jira.Username
        self.api_token = config.Jira.Jira_API_Token
        self._jira: Optional[JIRA] = None
        self._connection_error: Optional[str] = None
        
        self.key_patterns = {
            "story": re.compile(config.Key_Patterns.Story),
            "project": re.compile(config.Key_Patterns.Project),
            "bug": re.compile(config.Key_Patterns.Bug),
            "epic": re.compile(config.Key_Patterns.Epic)
        }
        
        self.jql_templates = {
            "story": config.JQL_Templates.Story,
            "project": config.JQL_Templates.Project,
            "bug": config.JQL_Templates.Bug,
            "epic": config.JQL_Templates.Epic
        }
    
    @property
    def jira(self) -> JIRA:
        """Lazy initialization of Jira client"""
        if self._jira is None:
            try:
                self._jira = JIRA(
                    server=self.jira_url,
                    basic_auth=(self.username, self.api_token),
                    get_server_info=False  # Don't connect during initialization
                )
                logger.info("Jira client initialized successfully")
            except Exception as e:
                self._connection_error = str(e)
                logger.error(f"Failed to initialize Jira client: {e}")
                raise RuntimeError(f"Jira service unavailable: {e}")
        return self._jira
    
    def identify_key_type(self, key: str) -> Optional[str]:
        """Identify the type of Jira key"""
        for key_type, pattern in self.key_patterns.items():
            if pattern.match(key):
                return key_type
        return None
    
    def get_jql_query(self, key: str) -> str:
        """Get JQL query for a given key"""
        key_type = self.identify_key_type(key)
        if key_type and key_type in self.jql_templates:
            return self.jql_templates[key_type].format(key=key)
        return f'key = "{key}"'
    
    def get_story(self, story_key: str) -> Optional[Dict[str, Any]]:
        """Get a single story from Jira"""
        try:
            issue = self.jira.issue(story_key)
            return self._format_issue(issue)
        except Exception as e:
            print(f"Error fetching story {story_key}: {e}")
            return None
    
    def get_stories_by_project(self, project_key: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Get stories from a Jira project"""
        try:
            jql = self.get_jql_query(project_key)
            issues = self.jira.search_issues(jql, maxResults=max_results)
            return [self._format_issue(issue) for issue in issues]
        except Exception as e:
            print(f"Error fetching stories for project {project_key}: {e}")
            return []
    
    def get_stories_by_keys(self, story_keys: List[str]) -> List[Dict[str, Any]]:
        """Get multiple stories by their keys"""
        stories = []
        for key in story_keys:
            story = self.get_story(key)
            if story:
                stories.append(story)
        return stories
    
    def _format_issue(self, issue) -> Dict[str, Any]:
        """Format Jira issue to standard dict"""
        fields = issue.fields
        
        acceptance_criteria = None
        if hasattr(fields, 'customfield_10000'):
            acceptance_criteria = fields.customfield_10000
        
        story_points = None
        if hasattr(fields, 'customfield_10016'):
            story_points = fields.customfield_10016
        
        return {
            "key": issue.key,
            "summary": fields.summary,
            "description": fields.description or "",
            "status": fields.status.name,
            "priority": fields.priority.name if fields.priority else "Medium",
            "issue_type": fields.issuetype.name,
            "acceptance_criteria": acceptance_criteria,
            "story_points": story_points,
            "assignee": fields.assignee.displayName if fields.assignee else None,
            "reporter": fields.reporter.displayName if fields.reporter else None,
            "created": str(fields.created),
            "updated": str(fields.updated)
        }
    
    def create_test_case(
        self,
        project_key: str,
        test_case: Dict[str, Any],
        story_key: Optional[str] = None
    ) -> Optional[str]:
        """Create a test case in Jira"""
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': test_case.get('title', 'Test Case'),
                'description': self._format_test_case_description(test_case),
                'issuetype': {'name': 'Test'},
            }
            
            if test_case.get('priority'):
                issue_dict['priority'] = {'name': test_case['priority']}
            
            new_issue = self.jira.create_issue(fields=issue_dict)
            
            if story_key:
                self.jira.create_issue_link(
                    type="Tests",
                    inwardIssue=new_issue.key,
                    outwardIssue=story_key
                )
            
            return new_issue.key
        except Exception as e:
            print(f"Error creating test case in Jira: {e}")
            return None
    
    def _format_test_case_description(self, test_case: Dict[str, Any]) -> str:
        """Format test case as Jira description"""
        description = f"{test_case.get('description', '')}\n\n"
        
        if test_case.get('preconditions'):
            description += f"*Preconditions:*\n{test_case['preconditions']}\n\n"
        
        description += "*Test Steps:*\n"
        for step in test_case.get('steps', []):
            description += f"{step['step_number']}. {step['action']}\n"
            description += f"   _Expected:_ {step['expected_result']}\n"
        
        if test_case.get('tags'):
            description += f"\n*Tags:* {', '.join(test_case['tags'])}"
        
        return description
    
    def update_test_with_automation(
        self,
        test_key: str,
        script_path: str,
        test_type: str
    ) -> bool:
        """Update test case with automation script information"""
        try:
            issue = self.jira.issue(test_key)
            
            comment = f"Automation script generated:\n"
            comment += f"Type: {test_type}\n"
            comment += f"Path: {script_path}\n"
            
            self.jira.add_comment(test_key, comment)
            
            return True
        except Exception as e:
            print(f"Error updating test {test_key} with automation: {e}")
            return False
    
    def create_test_execution(
        self,
        project_key: str,
        test_keys: List[str],
        execution_summary: str
    ) -> Optional[str]:
        """Create a test execution in Jira"""
        try:
            issue_dict = {
                'project': {'key': project_key},
                'summary': execution_summary,
                'issuetype': {'name': 'Test Execution'},
            }
            
            execution = self.jira.create_issue(fields=issue_dict)
            
            for test_key in test_keys:
                self.jira.create_issue_link(
                    type="Tests",
                    inwardIssue=execution.key,
                    outwardIssue=test_key
                )
            
            return execution.key
        except Exception as e:
            print(f"Error creating test execution: {e}")
            return None
    
    def update_test_execution_results(
        self,
        execution_key: str,
        results: List[Dict[str, Any]]
    ) -> bool:
        """Update test execution with results"""
        try:
            comment = "Test Execution Results:\n\n"
            
            for result in results:
                test_key = result.get('test_key', 'Unknown')
                status = result.get('status', 'Unknown')
                duration = result.get('duration_ms', 0)
                error = result.get('error', '')
                
                comment += f"*{test_key}*: {status} ({duration}ms)\n"
                if error:
                    comment += f"Error: {error}\n"
                comment += "\n"
            
            self.jira.add_comment(execution_key, comment)
            
            return True
        except Exception as e:
            print(f"Error updating test execution results: {e}")
            return False
    
    def get_traceability_matrix(
        self,
        project_key: str
    ) -> List[Dict[str, Any]]:
        """Get traceability matrix for a project"""
        try:
            jql = f'project = "{project_key}" AND type = "Story"'
            stories = self.jira.search_issues(jql, maxResults=100)
            
            matrix = []
            for story in stories:
                links = self.jira.issue(story.key).fields.issuelinks
                
                tests = []
                for link in links:
                    if hasattr(link, 'outwardIssue') and link.type.name == "Tests":
                        tests.append({
                            'key': link.outwardIssue.key,
                            'summary': link.outwardIssue.fields.summary,
                            'status': link.outwardIssue.fields.status.name
                        })
                
                matrix.append({
                    'story_key': story.key,
                    'story_summary': story.fields.summary,
                    'tests': tests,
                    'coverage': len(tests) > 0
                })
            
            return matrix
        except Exception as e:
            print(f"Error getting traceability matrix: {e}")
            return []

_jira_service_singleton: Optional[JiraService] = None

def get_jira_service() -> JiraService:
    """Get or create the Jira service singleton"""
    global _jira_service_singleton
    if _jira_service_singleton is None:
        _jira_service_singleton = JiraService()
    return _jira_service_singleton
