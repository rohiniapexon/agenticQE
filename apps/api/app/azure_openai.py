from openai import AzureOpenAI
from typing import List, Optional, Dict, Any
from app.config import config
import json

class AzureOpenAIService:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=config.Azure.AzureApiKey,
            api_version=config.Openai.API_Version,
            azure_endpoint=config.Azure.AzureEndpoint
        )
        self.embedding_model = config.Azure.EmbeddingModel
        self.chat_model = config.Openai.Engine
        self.temperature = config.Openai_Settings.openai_temperature
        self.max_tokens = config.Openai_Settings.openai_max_tokens
    
    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for text using Azure OpenAI"""
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return [0.0] * 1536
    
    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.embedding_model
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return [[0.0] * 1536 for _ in texts]
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        response_format: Optional[Dict[str, str]] = None
    ) -> str:
        """Generate chat completion using Azure OpenAI"""
        try:
            kwargs = {
                "model": self.chat_model,
                "messages": messages,
                "temperature": temperature or self.temperature,
                "max_tokens": max_tokens or self.max_tokens
            }
            
            if response_format:
                kwargs["response_format"] = response_format
            
            response = self.client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error in chat completion: {e}")
            return ""
    
    def generate_test_cases(
        self,
        user_story: str,
        app_context: Dict[str, Any],
        domain: str,
        num_cases: int,
        test_types: List[str]
    ) -> List[Dict[str, Any]]:
        """Generate test cases from user story and app context"""
        system_prompt = f"""You are an expert QA engineer specializing in {domain} applications.
Generate detailed, comprehensive test cases that cover all aspects of the user story.
Focus on {', '.join(test_types)} testing.

Return a JSON array of test cases with this structure:
{{
  "title": "Test case title",
  "description": "Detailed description",
  "priority": "High/Medium/Low",
  "preconditions": "Any preconditions",
  "steps": [
    {{"step_number": 1, "action": "Action to perform", "expected_result": "Expected outcome", "data": {{}}}},
    ...
  ],
  "tags": ["tag1", "tag2"],
  "test_data": {{}}
}}"""
        
        user_prompt = f"""User Story: {user_story}

Application Context:
- URL: {app_context.get('url', 'N/A')}
- Available Elements: {json.dumps(app_context.get('elements', []), indent=2)}
- Page Structure: {json.dumps(app_context.get('structure', {}), indent=2)}

Generate {num_cases} detailed test cases covering {', '.join(test_types)} scenarios."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = self.chat_completion(
            messages=messages,
            response_format={"type": "json_object"}
        )
        
        try:
            result = json.loads(response)
            if isinstance(result, dict) and "test_cases" in result:
                return result["test_cases"]
            elif isinstance(result, list):
                return result
            else:
                return []
        except json.JSONDecodeError:
            print(f"Error parsing test cases response: {response}")
            return []
    
    def generate_playwright_script(
        self,
        test_case: Dict[str, Any],
        pom_classes: List[str],
        script_type: str = "typescript"
    ) -> str:
        """Generate Playwright test script from test case"""
        system_prompt = f"""You are an expert in Playwright test automation.
Generate a {script_type} test script following Page Object Model (POM) design pattern.
Use the provided POM classes and ensure the script is production-ready with proper error handling."""
        
        user_prompt = f"""Test Case:
{json.dumps(test_case, indent=2)}

Available POM Classes:
{chr(10).join(pom_classes)}

Generate a complete Playwright {script_type} test script that:
1. Uses the POM classes
2. Implements all test steps
3. Includes proper assertions
4. Has error handling
5. Uses stable selectors (prefer getByRole, getByLabel, getByTestId)"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages=messages)
    
    def generate_bdd_feature(
        self,
        test_case: Dict[str, Any]
    ) -> str:
        """Generate BDD Gherkin feature file from test case"""
        system_prompt = """You are an expert in BDD and Gherkin syntax.
Generate a well-structured Gherkin feature file with proper Given-When-Then steps."""
        
        user_prompt = f"""Test Case:
{json.dumps(test_case, indent=2)}

Generate a Gherkin feature file with:
1. Feature description
2. Scenario with proper Given-When-Then steps
3. Examples table if applicable
4. Tags for categorization"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages=messages)
    
    def generate_step_definitions(
        self,
        feature_file: str,
        pom_classes: List[str]
    ) -> str:
        """Generate BDD step definitions from feature file"""
        system_prompt = """You are an expert in Cucumber/BDD step definitions with Playwright.
Generate TypeScript step definitions that use the provided POM classes."""
        
        user_prompt = f"""Feature File:
{feature_file}

Available POM Classes:
{chr(10).join(pom_classes)}

Generate complete step definitions that:
1. Use the POM classes
2. Implement all steps from the feature file
3. Include proper assertions
4. Have error handling"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages=messages)
    
    def generate_pom_class(
        self,
        page_name: str,
        page_url: str,
        elements: List[Dict[str, Any]]
    ) -> str:
        """Generate Page Object Model class"""
        system_prompt = """You are an expert in Page Object Model design pattern with Playwright.
Generate a TypeScript POM class with proper encapsulation and reusable methods."""
        
        user_prompt = f"""Page: {page_name}
URL: {page_url}

Elements:
{json.dumps(elements, indent=2)}

Generate a POM class that:
1. Encapsulates all page elements
2. Provides reusable methods for interactions
3. Uses stable selectors (prefer getByRole, getByLabel, getByTestId)
4. Includes proper typing
5. Has error handling"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(messages=messages)
    
    def heal_selector(
        self,
        element_description: str,
        page_context: Dict[str, Any],
        failed_selector: str
    ) -> Dict[str, Any]:
        """Generate healed selector using AI"""
        system_prompt = """You are an expert in web element selection and Playwright selectors.
Analyze the failed selector and page context to suggest better, more stable selectors."""
        
        user_prompt = f"""Element Description: {element_description}
Failed Selector: {failed_selector}

Page Context:
{json.dumps(page_context, indent=2)}

Suggest 3-5 alternative selectors ranked by stability and reliability.
Return JSON with this structure:
{{
  "candidates": [
    {{"selector": "selector string", "type": "role/label/testid/css", "confidence": 0.95, "reasoning": "why this is stable"}},
    ...
  ],
  "recommended": "best selector"
}}"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = self.chat_completion(
            messages=messages,
            response_format={"type": "json_object"}
        )
        
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {"candidates": [], "recommended": failed_selector}

azure_openai_service = AzureOpenAIService()
