import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';

interface Project {
  id?: number;
  name: string;
  description: string;
  app_url: string;
  credentials?: any;
}

@Component({
  selector: 'app-test-generation',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  template: `
    <div class="container">
      <h1>Agentic Testing Platform</h1>
      
      <div class="card">
        <h2>Project Configuration</h2>
        <form (ngSubmit)="createProject()">
          <div class="form-group">
            <label>Project Name</label>
            <input type="text" [(ngModel)]="project.name" name="name" required>
          </div>
          
          <div class="form-group">
            <label>Description</label>
            <textarea [(ngModel)]="project.description" name="description"></textarea>
          </div>
          
          <div class="form-group">
            <label>Application URL</label>
            <input type="url" [(ngModel)]="project.app_url" name="app_url" required>
          </div>
          
          <button type="submit" class="btn-primary">Create Project</button>
        </form>
      </div>

      <div class="card" *ngIf="currentProjectId">
        <h2>Test Generation</h2>
        <form (ngSubmit)="generateTests()">
          <div class="form-group">
            <label>Application URL</label>
            <input type="url" [(ngModel)]="testGenRequest.app_url" name="test_app_url" required>
          </div>
          
          <div class="form-group">
            <label>Username (optional)</label>
            <input type="text" [(ngModel)]="credentials.username" name="username">
          </div>
          
          <div class="form-group">
            <label>Password (optional)</label>
            <input type="password" [(ngModel)]="credentials.password" name="password">
          </div>
          
          <div class="form-group">
            <label>Domain</label>
            <select [(ngModel)]="testGenRequest.domain" name="domain">
              <option value="general">General</option>
              <option value="ecommerce">E-commerce</option>
              <option value="banking">Banking</option>
              <option value="healthcare">Healthcare</option>
              <option value="social_media">Social Media</option>
            </select>
          </div>
          
          <div class="form-group">
            <label>Number of Test Cases</label>
            <input type="number" [(ngModel)]="testGenRequest.num_testcases" name="num_testcases" min="1" max="50">
          </div>
          
          <div class="form-group">
            <label>Test Types</label>
            <div class="checkbox-group">
              <label><input type="checkbox" [(ngModel)]="testTypes.smoke" name="smoke"> Smoke</label>
              <label><input type="checkbox" [(ngModel)]="testTypes.regression" name="regression"> Regression</label>
              <label><input type="checkbox" [(ngModel)]="testTypes.accessibility" name="accessibility"> Accessibility</label>
              <label><input type="checkbox" [(ngModel)]="testTypes.negative" name="negative"> Negative</label>
            </div>
          </div>
          
          <div class="form-group">
            <label>User Stories (one per line)</label>
            <textarea [(ngModel)]="userStoriesText" name="user_stories" rows="5" 
                      placeholder="As a user, I want to..."></textarea>
          </div>
          
          <div class="form-group">
            <label>Jira Story Keys (comma-separated)</label>
            <input type="text" [(ngModel)]="jiraKeysText" name="jira_keys" 
                   placeholder="PROJ-123, PROJ-124">
          </div>
          
          <button type="submit" class="btn-primary" [disabled]="isGenerating">
            {{ isGenerating ? 'Generating...' : 'Generate Tests' }}
          </button>
        </form>
      </div>

      <div class="card" *ngIf="generatedTests.length > 0">
        <h2>Generated Tests</h2>
        <div class="test-list">
          <div *ngFor="let test of generatedTests" class="test-item">
            <h3>{{ test.title }}</h3>
            <p>{{ test.description }}</p>
            <span class="badge">{{ test.type }}</span>
            <span class="badge priority">{{ test.priority }}</span>
          </div>
        </div>
      </div>

      <div class="card" *ngIf="currentProjectId">
        <h2>Jira Integration</h2>
        <div class="form-group">
          <label>Jira Project Key</label>
          <input type="text" [(ngModel)]="jiraProjectKey" name="jira_project_key" placeholder="PROJ">
        </div>
        
        <button (click)="pullJiraStories()" class="btn-secondary">Pull Stories from Jira</button>
        <button (click)="pushTestsToJira()" class="btn-secondary">Push Tests to Jira</button>
        
        <div *ngIf="jiraStories.length > 0" class="story-list">
          <h3>Jira Stories</h3>
          <div *ngFor="let story of jiraStories" class="story-item">
            <strong>{{ story.key }}</strong>: {{ story.summary }}
          </div>
        </div>
      </div>

      <div class="status-message" *ngIf="statusMessage">
        <p [class.error]="isError">{{ statusMessage }}</p>
      </div>
    </div>
  `,
  styles: [`
    .container {
      max-width: 1200px;
      margin: 0 auto;
      padding: 20px;
    }
    
    h1 {
      color: #333;
      margin-bottom: 30px;
    }
    
    .card {
      background: white;
      border-radius: 8px;
      padding: 24px;
      margin-bottom: 24px;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    h2 {
      color: #444;
      margin-bottom: 20px;
      font-size: 1.5rem;
    }
    
    .form-group {
      margin-bottom: 16px;
    }
    
    label {
      display: block;
      margin-bottom: 8px;
      font-weight: 500;
      color: #555;
    }
    
    input[type="text"],
    input[type="url"],
    input[type="password"],
    input[type="number"],
    select,
    textarea {
      width: 100%;
      padding: 10px;
      border: 1px solid #ddd;
      border-radius: 4px;
      font-size: 14px;
    }
    
    textarea {
      resize: vertical;
    }
    
    .checkbox-group {
      display: flex;
      gap: 16px;
      flex-wrap: wrap;
    }
    
    .checkbox-group label {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: normal;
    }
    
    .btn-primary,
    .btn-secondary {
      padding: 12px 24px;
      border: none;
      border-radius: 4px;
      font-size: 14px;
      font-weight: 500;
      cursor: pointer;
      margin-right: 12px;
    }
    
    .btn-primary {
      background: #007bff;
      color: white;
    }
    
    .btn-primary:hover {
      background: #0056b3;
    }
    
    .btn-primary:disabled {
      background: #ccc;
      cursor: not-allowed;
    }
    
    .btn-secondary {
      background: #6c757d;
      color: white;
    }
    
    .btn-secondary:hover {
      background: #545b62;
    }
    
    .test-list,
    .story-list {
      margin-top: 16px;
    }
    
    .test-item,
    .story-item {
      padding: 16px;
      border: 1px solid #e0e0e0;
      border-radius: 4px;
      margin-bottom: 12px;
    }
    
    .test-item h3 {
      margin: 0 0 8px 0;
      color: #333;
    }
    
    .test-item p {
      margin: 0 0 8px 0;
      color: #666;
    }
    
    .badge {
      display: inline-block;
      padding: 4px 8px;
      border-radius: 4px;
      font-size: 12px;
      margin-right: 8px;
      background: #e9ecef;
      color: #495057;
    }
    
    .badge.priority {
      background: #ffc107;
      color: #000;
    }
    
    .status-message {
      margin-top: 16px;
      padding: 12px;
      border-radius: 4px;
      background: #d4edda;
      color: #155724;
    }
    
    .status-message.error {
      background: #f8d7da;
      color: #721c24;
    }
  `]
})
export class TestGenerationComponent {
  apiUrl = `http://${window.location.hostname}:9000/api`;
  
  project: Project = {
    name: '',
    description: '',
    app_url: ''
  };
  
  currentProjectId: number | null = null;
  
  testGenRequest = {
    project_id: 0,
    app_url: '',
    domain: 'general',
    num_testcases: 5,
    test_types: [] as string[],
    user_stories: [] as string[],
    jira_keys: [] as string[]
  };
  
  credentials = {
    username: '',
    password: ''
  };
  
  testTypes = {
    smoke: true,
    regression: true,
    accessibility: false,
    negative: false
  };
  
  userStoriesText = '';
  jiraKeysText = '';
  jiraProjectKey = '';
  
  generatedTests: any[] = [];
  jiraStories: any[] = [];
  
  isGenerating = false;
  statusMessage = '';
  isError = false;
  
  constructor(private http: HttpClient) {}
  
  createProject() {
    this.http.post(`${this.apiUrl}/projects`, this.project).subscribe({
      next: (response: any) => {
        this.currentProjectId = response.id;
        this.testGenRequest.project_id = response.id;
        this.showStatus('Project created successfully!');
      },
      error: (error) => {
        this.showStatus('Error creating project: ' + error.message, true);
      }
    });
  }
  
  generateTests() {
    this.isGenerating = true;
    
    this.testGenRequest.test_types = [];
    if (this.testTypes.smoke) this.testGenRequest.test_types.push('smoke');
    if (this.testTypes.regression) this.testGenRequest.test_types.push('regression');
    if (this.testTypes.accessibility) this.testGenRequest.test_types.push('accessibility');
    if (this.testTypes.negative) this.testGenRequest.test_types.push('negative');
    
    if (this.userStoriesText) {
      this.testGenRequest.user_stories = this.userStoriesText.split('\n').filter(s => s.trim());
    }
    
    if (this.jiraKeysText) {
      this.testGenRequest.jira_keys = this.jiraKeysText.split(',').map(k => k.trim()).filter(k => k);
    }
    
    const requestBody = {
      ...this.testGenRequest,
      credentials: this.credentials.username ? this.credentials : undefined
    };
    
    this.http.post(`${this.apiUrl}/generate-tests`, requestBody).subscribe({
      next: (response: any) => {
        this.showStatus('Test generation started! This may take a few minutes...');
        setTimeout(() => this.loadTests(), 5000);
      },
      error: (error) => {
        this.isGenerating = false;
        this.showStatus('Error generating tests: ' + error.message, true);
      }
    });
  }
  
  loadTests() {
    this.http.get(`${this.apiUrl}/projects/${this.currentProjectId}/tests`).subscribe({
      next: (response: any) => {
        this.generatedTests = response;
        this.isGenerating = false;
        if (response.length > 0) {
          this.showStatus(`Generated ${response.length} tests successfully!`);
        } else {
          setTimeout(() => this.loadTests(), 5000);
        }
      },
      error: (error) => {
        this.isGenerating = false;
        this.showStatus('Error loading tests: ' + error.message, true);
      }
    });
  }
  
  pullJiraStories() {
    const request = {
      project_id: this.currentProjectId,
      jira_project_key: this.jiraProjectKey,
      pull_stories: true,
      push_testcases: false
    };
    
    this.http.post(`${this.apiUrl}/jira/pull-stories`, request).subscribe({
      next: (response: any) => {
        this.jiraStories = response;
        this.showStatus(`Pulled ${response.length} stories from Jira`);
      },
      error: (error) => {
        this.showStatus('Error pulling Jira stories: ' + error.message, true);
      }
    });
  }
  
  pushTestsToJira() {
    const request = {
      project_id: this.currentProjectId,
      jira_project_key: this.jiraProjectKey,
      pull_stories: false,
      push_testcases: true
    };
    
    this.http.post(`${this.apiUrl}/jira/push-tests`, request).subscribe({
      next: (response: any) => {
        this.showStatus(`Pushed ${response.count} tests to Jira`);
      },
      error: (error) => {
        this.showStatus('Error pushing tests to Jira: ' + error.message, true);
      }
    });
  }
  
  showStatus(message: string, isError = false) {
    this.statusMessage = message;
    this.isError = isError;
    setTimeout(() => {
      this.statusMessage = '';
    }, 5000);
  }
}
