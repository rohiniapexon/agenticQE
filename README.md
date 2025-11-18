# Agentic Testing Platform

Enterprise-level AI-powered test automation platform with self-healing capabilities, LangGraph orchestration, and comprehensive Jira integration.

## Features

### Core Capabilities
- **AI-Powered Test Generation**: Automatically generate test cases from user stories and application analysis using Azure OpenAI (GPT-4-32k)
- **LangGraph Agent Orchestration**: Sophisticated multi-agent workflow for test generation, script creation, and execution
- **Self-Healing Playwright Tests**: Automatic selector healing using pgvector similarity search and AI
- **Dual Test Formats**: Generate both TypeScript and BDD/Cucumber test scripts
- **Page Object Model (POM)**: Automatic generation of maintainable POM classes
- **Jira Integration**: Pull stories, push test cases, and sync execution results with lazy initialization for resilience
- **Traceability Matrix**: Complete requirements-to-tests mapping
- **Vector Embeddings**: PostgreSQL with pgvector for semantic search and selector healing
- **Angular UI**: User-friendly interface for test generation configuration
- **React Dashboard**: Comprehensive analytics, test results, and traceability visualization

### Technology Stack
- **Backend**: FastAPI (Python 3.12), LangGraph, LangChain, SQLAlchemy, Poetry
- **Frontend**: Angular 20 (Vite-based), React 18, TypeScript, Vite
- **Database**: PostgreSQL 15 with pgvector extension
- **Cache**: Redis 7
- **Testing**: Playwright with TypeScript, Cucumber/BDD
- **AI**: Azure OpenAI (GPT-4-32k, text-embedding-ada-002)
- **Integration**: Jira Cloud REST API (with lazy initialization)
- **Deployment**: Docker, Docker Compose, Nginx

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Nginx Reverse Proxy (Port 80)           │
│  /ui → Angular (4200)  /dashboard → React (5173)            │
│  /api → FastAPI (9000)                                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────┬──────────────┬──────────────┬──────────────┐
│  Angular UI  │   React      │   FastAPI    │  PostgreSQL  │
│  (Port 4200) │  Dashboard   │   Backend    │  + pgvector  │
│              │  (Port 5173) │  (Port 9000) │  (Port 5432) │
└──────────────┴──────────────┴──────────────┴──────────────┘
                              ↓
┌──────────────┬──────────────┬──────────────────────────────┐
│    Redis     │  Playwright  │      LangGraph Agents        │
│  (Port 6379) │   Runner     │  (Test Generation Workflow)  │
└──────────────┴──────────────┴──────────────────────────────┘
```

## Project Structure

```
agentic-testing-platform/
├── apps/
│   ├── api/                    # FastAPI backend
│   │   ├── app/
│   │   │   ├── main.py        # FastAPI application
│   │   │   ├── agents.py      # LangGraph test generation agents
│   │   │   ├── jira_service.py # Jira integration (lazy init)
│   │   │   ├── self_healing.py # Self-healing selector engine
│   │   │   ├── azure_openai.py # Azure OpenAI service
│   │   │   ├── models.py      # SQLAlchemy models
│   │   │   ├── schemas.py     # Pydantic schemas
│   │   │   ├── database.py    # Database connection
│   │   │   └── config.py      # Configuration management
│   │   ├── pyproject.toml     # Poetry dependencies
│   │   └── poetry.lock
│   ├── angular-ui/            # Angular 20 input UI
│   │   ├── src/
│   │   ├── angular.json
│   │   └── package.json
│   ├── dashboard/             # React visualization dashboard
│   │   ├── src/
│   │   ├── vite.config.ts
│   │   └── package.json
│   └── runner/                # Playwright test runner
│       ├── tests/
│       ├── pages/             # Page Object Models
│       ├── playwright.config.ts
│       └── package.json
├── config/
│   └── config.json            # Application configuration
├── db/
│   └── init.sql              # Database initialization
├── infra/
│   └── docker/
│       ├── Dockerfile.api
│       ├── Dockerfile.angular
│       └── Dockerfile.dashboard
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Prerequisites

- **Docker** (20.10+) and **Docker Compose** (1.29+)
- **Node.js** (20.x) and **npm** (10.x)
- **Python** (3.12+) and **Poetry** (1.7+)
- **Git**
- **VSCode** (recommended IDE)
- **Azure OpenAI API** credentials
- **Jira** account with API token (optional, platform works without it)

## Configuration

Create or update `config/config.json` with your credentials:

```json
{
  "App": {
    "BaseDir": "/home/ubuntu/agentic-testing-platform",
    "Mode": 0,
    "Host": "0.0.0.0",
    "Port": 9000
  },
  "Openai": {
    "API_Type": "azure",
    "API_Base": "https://your-endpoint.openai.azure.com/",
    "API_Key": "your-azure-openai-api-key",
    "API_Version": "2023-07-01-preview",
    "Engine": "gpt-4-32k"
  },
  "Azure": {
    "AzureApiKey": "your-azure-api-key",
    "AzureEndpoint": "https://your-endpoint.openai.azure.com/",
    "EmbeddingModel": "text-embedding-ada-002"
  },
  "Jira": {
    "JiraUrl": "https://your-company.atlassian.net/",
    "Username": "your-email@company.com",
    "Jira_API_Token": "your-jira-api-token"
  },
  "Database": {
    "host": "postgres",
    "port": 5432,
    "database": "agentic_testing",
    "user": "postgres",
    "password": "postgres"
  },
  "Redis": {
    "host": "redis",
    "port": 6379,
    "db": 0
  }
}
```

**Note**: Jira configuration is optional. The platform uses lazy initialization and will work without Jira credentials. Jira features will only be activated when you use Jira-specific endpoints.

## VSCode Setup Guide

### 1. Install VSCode Extensions

Open VSCode and install these recommended extensions:

#### Python Development
- **Python** (ms-python.python) - Python language support
- **Pylance** (ms-python.vscode-pylance) - Fast Python language server
- **Black Formatter** (ms-python.black-formatter) - Python code formatter
- **Flake8** (ms-python.flake8) - Python linter

#### Frontend Development
- **Angular Language Service** (Angular.ng-template) - Angular template support
- **ESLint** (dbaeumer.vscode-eslint) - JavaScript/TypeScript linter
- **Prettier** (esbenp.prettier-vscode) - Code formatter
- **Vite** (antfu.vite) - Vite integration

#### Testing & Automation
- **Playwright Test for VSCode** (ms-playwright.playwright) - Playwright test runner

#### DevOps & Tools
- **Docker** (ms-azuretools.vscode-docker) - Docker support
- **GitLens** (eamodio.gitlens) - Git supercharged
- **Thunder Client** (rangav.vscode-thunder-client) - API testing

### 2. Configure VSCode Workspace

Create `.vscode/settings.json` in the project root:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/apps/api/.venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": false,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "python.analysis.typeCheckingMode": "basic",
  "python.analysis.autoImportCompletions": true,
  
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true,
    "source.fixAll.eslint": true
  },
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[json]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  
  "files.exclude": {
    "**/__pycache__": true,
    "**/.pytest_cache": true,
    "**/node_modules": true,
    "**/.angular": true
  },
  
  "search.exclude": {
    "**/node_modules": true,
    "**/dist": true,
    "**/.venv": true,
    "**/__pycache__": true
  }
}
```

Create `.vscode/launch.json` for debugging:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "FastAPI: Debug",
      "type": "python",
      "request": "launch",
      "module": "fastapi",
      "args": [
        "dev",
        "app/main.py",
        "--host",
        "0.0.0.0",
        "--port",
        "9000"
      ],
      "cwd": "${workspaceFolder}/apps/api",
      "env": {
        "PYTHONPATH": "${workspaceFolder}/apps/api"
      },
      "console": "integratedTerminal",
      "justMyCode": false
    },
    {
      "name": "Playwright: Debug Current Test",
      "type": "node",
      "request": "launch",
      "program": "${workspaceFolder}/apps/runner/node_modules/.bin/playwright",
      "args": [
        "test",
        "${file}",
        "--headed",
        "--debug"
      ],
      "cwd": "${workspaceFolder}/apps/runner",
      "console": "integratedTerminal"
    }
  ]
}
```

### 3. Setup Python Environment

```bash
# Navigate to API directory
cd apps/api

# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Verify installation
python --version
poetry --version
```

### 4. Setup Node.js Dependencies

```bash
# Angular UI
cd apps/angular-ui
npm install

# React Dashboard
cd ../dashboard
npm install

# Playwright Runner
cd ../runner
npm install
npx playwright install
npx playwright install-deps
```

### 5. Run Development Servers from VSCode

Open VSCode integrated terminal (Ctrl+` or Cmd+`) and run:

**Terminal 1 - Backend API**:
```bash
cd apps/api
poetry run fastapi dev app/main.py --host 0.0.0.0 --port 9000
```

**Terminal 2 - Angular UI**:
```bash
cd apps/angular-ui
npm start
```

**Terminal 3 - React Dashboard**:
```bash
cd apps/dashboard
npm run dev
```

**Terminal 4 - Database & Redis**:
```bash
docker-compose up postgres redis
```

### 6. VSCode Keyboard Shortcuts

- **F5**: Start debugging (uses launch.json)
- **Ctrl+Shift+P**: Command palette
- **Ctrl+`**: Toggle terminal
- **Ctrl+Shift+F**: Search across files
- **Ctrl+P**: Quick file open
- **F12**: Go to definition
- **Shift+F12**: Find all references
- **Ctrl+Space**: Trigger IntelliSense

## Quick Start with Docker

### 1. Clone and Configure

```bash
git clone <repository-url>
cd agentic-testing-platform

# Update config/config.json with your credentials
nano config/config.json
```

### 2. Start All Services

```bash
docker-compose up -d --build
```

### 3. Verify Services

```bash
# Check all services are running
docker-compose ps

# Check logs
docker-compose logs -f

# Check specific service
docker-compose logs -f api
```

### 4. Access Applications

- **Angular UI**: http://localhost:4200
- **React Dashboard**: http://localhost:5173
- **API Documentation**: http://localhost:9000/docs
- **Health Check**: http://localhost:9000/healthz

### 5. Stop Services

```bash
docker-compose down
```

## Deployment to EC2

### Prerequisites

- AWS EC2 instance (Ubuntu 24.04 LTS, t3.large or larger recommended)
- Security group with ports open: 22 (SSH), 80 (HTTP), 443 (HTTPS - optional)
- SSH key pair for EC2 access
- At least 8GB RAM and 20GB disk space
- Public IP or Elastic IP assigned

### Step-by-Step Deployment

#### 1. Prepare EC2 Instance

```bash
# Connect to EC2
ssh -i your-key.pem ubuntu@your-ec2-public-ip

# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo apt-get install -y docker-compose

# Install Git
sudo apt-get install -y git

# Logout and login again for group changes
exit
```

#### 2. Transfer Project Files

**Option A: Using Git (Recommended)**
```bash
ssh -i your-key.pem ubuntu@your-ec2-public-ip
git clone <your-github-repo-url> ~/agentic-testing-platform
cd ~/agentic-testing-platform
```

**Option B: Using tar over SSH (if not using Git)**
```bash
# From your local machine
cd /path/to/agentic-testing-platform
tar czf - \
  --exclude='**/node_modules' \
  --exclude='**/.angular' \
  --exclude='**/dist' \
  --exclude='**/__pycache__' \
  --exclude='**/.pytest_cache' \
  --exclude='**/.venv' \
  . | \
  ssh -i your-key.pem ubuntu@your-ec2-public-ip \
  "mkdir -p ~/agentic-testing-platform && cd ~/agentic-testing-platform && tar xzf -"
```

#### 3. Configure Application

```bash
ssh -i your-key.pem ubuntu@your-ec2-public-ip
cd ~/agentic-testing-platform

# Update configuration
nano config/config.json

# Update BaseDir to EC2 path
# "BaseDir": "/home/ubuntu/agentic-testing-platform"

# Add your Azure OpenAI and Jira credentials
```

#### 4. Start Services with Docker

```bash
cd ~/agentic-testing-platform

# Build and start all services
docker-compose up -d --build

# Wait for services to start (30-60 seconds)
sleep 30

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

#### 5. Install and Configure Nginx

```bash
# Install Nginx
sudo apt-get install -y nginx

# Create Nginx configuration
sudo nano /etc/nginx/sites-available/agentic
```

Paste this configuration:

```nginx
server {
    listen 80;
    server_name _;
    client_max_body_size 100M;

    # Angular UI
    location /ui {
        rewrite ^/ui(/.*)$ $1 break;
        proxy_pass http://localhost:4200;
        proxy_set_header Host localhost;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # Dashboard
    location /dashboard {
        rewrite ^/dashboard(/.*)$ $1 break;
        proxy_pass http://localhost:5173;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # API
    location /api {
        rewrite ^/api(/.*)$ $1 break;
        proxy_pass http://localhost:9000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # Root redirects to dashboard
    location = / {
        return 301 /dashboard/;
    }
}
```

Enable the configuration:

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/agentic /etc/nginx/sites-enabled/

# Remove default site
sudo rm -f /etc/nginx/sites-enabled/default

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx

# Enable Nginx on boot
sudo systemctl enable nginx
```

#### 6. Configure Auto-Restart on Reboot

Update `docker-compose.yml` to add restart policies:

```bash
nano docker-compose.yml
```

Add `restart: unless-stopped` to all services:

```yaml
services:
  postgres:
    restart: unless-stopped
    # ... rest of config
  
  redis:
    restart: unless-stopped
    # ... rest of config
  
  api:
    restart: unless-stopped
    # ... rest of config
  
  angular-ui:
    restart: unless-stopped
    # ... rest of config
  
  dashboard:
    restart: unless-stopped
    # ... rest of config
```

Restart services:

```bash
docker-compose down
docker-compose up -d
```

#### 7. Verify Deployment

```bash
# Check all containers are running
docker-compose ps

# Test API health
curl http://localhost:9000/healthz

# Test through Nginx
curl http://localhost/api/healthz
```

Access from your browser:
- **Angular UI**: http://your-ec2-public-ip/ui/
- **React Dashboard**: http://your-ec2-public-ip/dashboard/
- **API Documentation**: http://your-ec2-public-ip/api/docs

#### 8. Monitor and Maintain

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f api

# Check disk space
df -h

# Clean up Docker resources
docker system prune -a -f --volumes

# Restart specific service
docker-compose restart api

# Update application
git pull
docker-compose up -d --build
```

### Troubleshooting Deployment

#### Services Not Starting

```bash
# Check logs for errors
docker-compose logs api
docker-compose logs angular-ui
docker-compose logs dashboard

# Check disk space (need at least 2GB free)
df -h

# Clean up if needed
docker system prune -a -f --volumes

# Rebuild from scratch
docker-compose down -v
docker-compose up -d --build
```

#### Nginx Not Working

```bash
# Check Nginx status
sudo systemctl status nginx

# Check Nginx error logs
sudo tail -f /var/log/nginx/error.log

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Verify pgvector extension
docker exec -it agentic-testing-postgres psql -U postgres -d agentic_testing -c "SELECT * FROM pg_extension WHERE extname = 'vector';"

# Restart database
docker-compose restart postgres
```

#### API Container Failing

```bash
# Check API logs
docker-compose logs api

# Common issues:
# 1. Jira connection - Platform now uses lazy init, should start without Jira
# 2. Database not ready - Wait 30 seconds and restart: docker-compose restart api
# 3. Missing dependencies - Rebuild: docker-compose up -d --build api
```

#### EC2 Connectivity Issues

```bash
# Check security group allows ports 22, 80
# Check instance is running in AWS console
# Try restarting instance if unresponsive
# Check system load: top, htop
# Check memory: free -h
```

## Usage

### 1. Create a Project

Navigate to Angular UI (http://localhost:4200 or http://your-ec2-ip/ui/):

1. Click "Create Project"
2. Enter project details:
   - Name
   - Description
   - Application URL
   - Credentials (if needed)
3. Click "Save"

### 2. Generate Test Cases

1. Select your project
2. Configure test generation:
   - **Application URL**: URL to crawl
   - **Credentials**: Login credentials if needed
   - **Domain**: Select domain (e-commerce, banking, healthcare, etc.)
   - **Number of Test Cases**: How many tests to generate
   - **Test Types**: Select types (smoke, regression, integration, etc.)
   - **User Stories**: Paste user stories OR
   - **Jira Keys**: Enter Jira ticket keys (e.g., PROJ-123, PROJ-124)
   - **Figma URL**: Optional Figma design link
3. Click "Generate Tests"

The LangGraph agent workflow will:
1. Fetch stories from Jira (if keys provided)
2. Crawl the application to extract UI elements
3. Generate detailed test cases using AI
4. Create Page Object Model classes
5. Generate TypeScript test scripts
6. Generate BDD/Gherkin test scripts
7. Store everything with vector embeddings
8. Optionally push test cases back to Jira

### 3. View Results

Open React Dashboard (http://localhost:5173 or http://your-ec2-ip/dashboard/):

- **Test Cases**: View all generated tests with details
- **Test Execution**: See test run history and results
- **Analytics**: View statistics, pass rates, flaky tests
- **Self-Healing**: Monitor selector healing events
- **Traceability Matrix**: See requirements-to-tests mapping

### 4. Execute Tests

```bash
cd apps/runner

# Run all tests
npm run test

# Run with UI visible
npm run test:headed

# Run specific test file
npx playwright test tests/example.spec.ts

# Run in debug mode
npm run test:debug

# Generate HTML report
npm run test:report
```

### 5. Jira Integration

**Pull Stories from Jira**:
1. Enter Jira project key or story keys
2. Click "Pull Stories"
3. Stories will be fetched and displayed

**Push Tests to Jira**:
1. Select tests to push
2. Enter Jira project key
3. Click "Push to Jira"
4. Test cases will be created as Test issues
5. Tests will be linked to original stories

## API Endpoints

### Projects
- `POST /api/projects` - Create project
- `GET /api/projects` - List all projects
- `GET /api/projects/{id}` - Get project details

### Test Generation
- `POST /api/generate-tests` - Generate tests (async background task)
- `GET /api/projects/{id}/tests` - List tests for project
- `GET /api/tests/{id}` - Get test details

### Jira Integration
- `POST /api/jira/pull-stories` - Pull stories from Jira
- `POST /api/jira/push-tests` - Push test cases to Jira

### Traceability
- `POST /api/traceability-matrix` - Get traceability matrix

### Self-Healing
- `POST /api/heal-selector` - Heal failed selector

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/projects/{id}/runs` - Get test runs

### Health Check
- `GET /healthz` - Health check endpoint

Full API documentation available at: http://localhost:9000/docs

## Self-Healing Mechanism

The platform includes an advanced self-healing engine that automatically fixes broken selectors:

### How It Works

1. **Selector Priority**: testid > role > label > text > css > xpath
2. **Multi-Candidate Registry**: Stores multiple selector options per element
3. **Vector Similarity Search**: Uses pgvector to find similar elements when selectors fail
4. **AI Fallback**: Uses Azure OpenAI to suggest new selectors based on context
5. **Stability Tracking**: Monitors selector success rates over time
6. **Automatic Updates**: Updates test scripts with healed selectors

### Healing Strategies

- **Attribute-based**: Tries alternative attributes (id, name, class)
- **Text-based**: Uses visible text content
- **Position-based**: Uses element position in DOM
- **Semantic**: Uses AI to understand element purpose
- **Visual**: Uses screenshot comparison (future)

## LangGraph Agent Workflow

The test generation uses a LangGraph state machine with these nodes:

```
START
  ↓
Fetch Jira Stories (if keys provided)
  ↓
Crawl Application (extract UI elements)
  ↓
Generate Test Cases (AI-powered)
  ↓
Save to Database (with vector embeddings)
  ↓
Generate POM Classes
  ↓
Generate TypeScript Scripts
  ↓
Generate BDD Scripts
  ↓
Push to Jira (optional)
  ↓
END
```

Each node is independent and can be retried, monitored, and debugged separately.

## Database Schema

Key tables:
- `projects` - Project configurations
- `tests` - Test cases with vector embeddings
- `test_runs` - Execution history
- `test_run_steps` - Individual step results
- `selectors` - Self-healing selector registry with candidates
- `documents` - Application context with vector embeddings
- `page_objects` - Generated POM classes
- `traceability` - Requirements-to-tests mapping

All text fields are stored with vector embeddings for semantic search using pgvector.

## Performance Tuning

- **Vector Search**: Adjust ivfflat lists parameter based on data size
- **Concurrent Tests**: Configure Playwright workers in playwright.config.ts
- **API Workers**: Use Celery for background job processing (future)
- **Caching**: Redis caching for embeddings and API responses
- **Database**: Use connection pooling, optimize indexes
- **Docker**: Allocate sufficient resources in docker-compose.yml

## Security Best Practices

- Store secrets in environment variables or AWS Secrets Manager
- Use HTTPS in production with SSL/TLS certificates
- Implement authentication and authorization (future)
- Sanitize user inputs
- Regular security updates for dependencies
- Use security groups to restrict access
- Enable CloudWatch logging
- Regular backups of PostgreSQL database

## Contributing

This is an enterprise-level platform. For modifications:
1. Follow existing code patterns and conventions
2. Add tests for new features
3. Update documentation
4. Ensure backward compatibility
5. Use type hints in Python
6. Follow Angular and React best practices

## License

Proprietary - Enterprise License

## Support

For issues and questions:
- Check logs: `docker-compose logs`
- Review API docs: http://localhost:9000/docs
- Check GitHub issues
- Contact development team

## Roadmap

- [ ] Support for additional LLM providers (OpenAI, Anthropic, etc.)
- [ ] Visual regression testing with screenshot comparison
- [ ] API testing capabilities
- [ ] Mobile testing support (iOS/Android)
- [ ] CI/CD pipeline integration (GitHub Actions, Jenkins, etc.)
- [ ] Advanced analytics and ML insights
- [ ] Multi-tenancy support
- [ ] RBAC and user management
- [ ] Test data management
- [ ] Performance testing integration
- [ ] Accessibility testing
- [ ] Cross-browser testing grid

## Acknowledgments

- Azure OpenAI for AI capabilities
- LangGraph for agentic orchestration
- Playwright for test automation
- FastAPI for backend framework
- Angular and React for frontend frameworks
- PostgreSQL and pgvector for vector search
- The open-source community
