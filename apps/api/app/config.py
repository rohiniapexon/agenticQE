import json
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

class AppConfig(BaseModel):
    BaseDir: str
    Mode: int
    Host: str
    Port: int

class OpenAIConfig(BaseModel):
    API_Type: str
    API_Base: str
    API_Key: str
    API_Version: str
    Engine: str

class AzureConfig(BaseModel):
    AzureApiKey: str
    AzureEndpoint: str
    EmbeddingModel: str

class AzureCognitiveSearchConfig(BaseModel):
    SearchServiceName: str
    SearchAdminKey: str
    IndexName: str

class JiraConfig(BaseModel):
    JiraUrl: str
    Username: str
    Jira_API_Token: str

class KeyPatternsConfig(BaseModel):
    Story: str
    Project: str
    Bug: str
    Epic: str

class JQLTemplatesConfig(BaseModel):
    Story: str
    Project: str
    Bug: str
    Epic: str

class ScriptAuthoringConfig(BaseModel):
    Url: str

class OpenAISettingsConfig(BaseModel):
    openai_model: str
    openai_temperature: float
    openai_max_tokens: int

class DatabaseConfig(BaseModel):
    host: str = "localhost"
    port: int = 5432
    database: str = "agentic_testing"
    user: str = "postgres"
    password: str = "postgres"

class RedisConfig(BaseModel):
    host: str = "localhost"
    port: int = 6379
    db: int = 0

class Config(BaseModel):
    App: AppConfig
    Output_Format: str
    Error_Message: str
    Openai: OpenAIConfig
    Azure: AzureConfig
    AzureCognitiveSearch: AzureCognitiveSearchConfig
    Jira: JiraConfig
    Key_Patterns: KeyPatternsConfig
    JQL_Templates: JQLTemplatesConfig
    script_Authoring: ScriptAuthoringConfig
    Openai_Settings: OpenAISettingsConfig
    Database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    Redis: RedisConfig = Field(default_factory=RedisConfig)

def load_config(config_path: Optional[str] = None) -> Config:
    if config_path is None:
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "config.json"
    else:
        config_path = Path(config_path)
    
    with open(config_path, 'r') as f:
        config_data = json.load(f)
    
    return Config(**config_data)

config = load_config()
