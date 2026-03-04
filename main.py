#!/usr/bin/env python3
"""
Autonomous GitHub Agent - Main Orchestrator
Simulates human-like full-stack development activity
"""

import json
import os
import sys
import random
import time
import subprocess
from datetime import datetime, timedelta
import requests
import git
from git import Repo

# Configuration
STATE_FILE = "state.json"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

class State:
    """Manages persistent state across runs"""
    
    def __init__(self):
        self.data = {
            "status": "IDLE",
            "current_project": None,
            "progress": 0,
            "last_run": None,
            "project_history": []
        }
        self.load()
    
    def load(self):
        """Load state from file"""
        if os.path.exists(STATE_FILE):
            try:
                with open(STATE_FILE, 'r') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"Error loading state: {e}")
    
    def save(self):
        """Save state to file"""
        self.data["last_run"] = datetime.now().isoformat()
        with open(STATE_FILE, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def reset(self):
        """Reset state to idle"""
        self.data = {
            "status": "IDLE",
            "current_project": None,
            "progress": 0,
            "last_run": datetime.now().isoformat(),
            "project_history": self.data.get("project_history", [])
        }
        self.save()

class Humanizer:
    """Adds human-like characteristics to code"""
    
    def __init__(self):
        self.noise_patterns = [
            "console.log('debug:', {variable});",
            "# TODO: consider refactoring this later",
            "# FIXME: edge case handling needed",
            "// console.log('temp debug');",
            "# This could be optimized",
            "// Potential performance improvement here"
        ]
    
    def inject_noise(self, code, variable=None):
        """Inject random noise patterns into code"""
        lines = code.split('\n')
        
        # Add console.log statements
        if random.random() < 0.3 and variable:
            log_line = self.noise_patterns[0].format(variable=variable)
            insert_pos = max(1, len(lines) // 2)
            lines.insert(insert_pos, log_line)
        
        # Add TODO comments
        if random.random() < 0.2:
            todo_line = random.choice(self.noise_patterns[1:])
            insert_pos = random.randint(0, len(lines))
            lines.insert(insert_pos, todo_line)
        
        return '\n'.join(lines)
    
    def generate_commit_message(self):
        """Generate casual commit messages"""
        messages = [
            "wip",
            "fixing bug",
            "refactor hook",
            "add component",
            "update styles",
            "fix padding",
            "add validation",
            "update deps",
            "clean up code",
            "add error handling"
        ]
        return random.choice(messages)

class LLMClient:
    """OpenRouter API client for LLM interactions"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1"
    
    def chat(self, messages, model="arcee-ai/trinity-large-preview:free"):
        """Send chat message to LLM"""
        if not self.api_key:
            raise ValueError("OpenRouter API key not configured")
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(
            f"{self.base_url}/chat",
            json=payload,
            headers=headers
        )
        
        if response.status_code != 200:
            raise Exception(f"LLM API error: {response.status_code} - {response.text}")
        
        return response.json().get("message", {}).get("content", "")

class GitHubClient:
    """GitHub API client"""
    
    def __init__(self, token):
        self.token = token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def create_repo(self, name, description=""): 
        """Create a new GitHub repository"""
        payload = {
            "name": name,
            "description": description,
            "private": False,
            "auto_init": False,
            "gitignore_template": "Node",
            "license_template": "mit"
        }
        
        response = requests.post(
            f"{self.base_url}/user/repos",
            headers=self.headers,
            json=payload
        )
        
        if response.status_code == 201:
            return response.json()
        else:
            raise Exception(f"Failed to create repo: {response.status_code} - {response.text}")
    
    def get_repo_url(self, owner, repo):
        """Get clone URL for repository"""
        response = requests.get(
            f"{self.base_url}/repos/{owner}/{repo}",
            headers=self.headers
        )
        
        if response.status_code == 200:
            return response.json().get("clone_url")
        else:
            raise Exception(f"Failed to get repo info: {response.status_code}")

class ProjectGenerator:
    """Generates full-stack project ideas and code"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
        self.frameworks = ["React", "Next.js", "Node.js", "Python"]
    
    def brainstorm_project(self):
        """Generate a new project idea"""
        prompt = """
Generate a unique full-stack web application idea. Include:
1. Project name and description
2. Tech stack (React, Next.js, Node.js, Python)
3. Key features
4. Target audience
5. Main components/pages needed

Keep it realistic and implementable within a few days of work.
"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        return response
    
    def generate_code(self, project_type, feature):
        """Generate code for a specific feature"""
        prompt = f"""
Generate working {project_type} code for this feature:

Feature: {feature}

Requirements:
- 100% functional code (no placeholders)
- Include proper imports and dependencies
- Add error handling
- Include realistic console.log statements
- Follow best practices for {project_type}

Output only the code, no explanations.
"""
        
        response = self.llm_client.chat([{"role": "user", "content": prompt}])
        return response

class Agent:
    """Main autonomous agent"""
    
    def __init__(self):
        self.state = State()
        self.humanizer = Humanizer()
        self.llm_client = LLMClient(OPENROUTER_API_KEY)
        self.github_client = GitHubClient(GITHUB_TOKEN)
        self.project_gen = ProjectGenerator(self.llm_client)
    
    def run(self):
        """Main execution loop"""
        print("Starting autonomous GitHub agent...")
        
        if self.state.data["status"] == "IDLE":
            self.handle_idle_state()
        elif self.state.data["status"] == "IN_PROGRESS":
            self.handle_in_progress_state()
        else:
            print("Unknown state, resetting to IDLE")
            self.state.reset()
        
        self.state.save()
    
    def handle_idle_state(self):
        """Handle idle state - brainstorm and start new project"""
        print("Brainstorming new project...")
        
        project_idea = self.project_gen.brainstorm_project()
        print(f"Project idea: {project_idea[:200]}...")
        
        # Extract project name
        project_name = self.extract_project_name(project_idea)
        
        # Create GitHub repo
        print(f"Creating repository: {project_name}")
        repo_info = self.github_client.create_repo(project_name, "Autonomous full-stack project")
        repo_url = repo_info["clone_url"]
        
        # Initialize local repo
        if not os.path.exists(project_name):
            os.makedirs(project_name)
        
        repo = Repo.init(project_name)
        origin = repo.create_remote("origin", repo_url)
        
        # Update state
        self.state.data["status"] = "IN_PROGRESS"
        self.state.data["current_project"] = {
            "name": project_name,
            "repo_url": repo_url,
            "start_time": datetime.now().isoformat(),
            "features": self.extract_features(project_idea)
        }
        self.state.data["progress"] = 0
        
        # Create initial commit
        self.create_initial_commit(repo, project_name, project_idea)
        
        print(f"Started new project: {project_name}")
    
    def handle_in_progress_state(self):
        """Handle in-progress state - continue working on current project"""
        project = self.state.data["current_project"]
        print(f"Continuing work on: {project['name']}")
        
        # Determine next feature to work on
        next_feature = self.determine_next_feature(project)
        
        if not next_feature:
            print("Project completed!")
            self.complete_project()
            return
        
        # Generate code for feature
        print(f"Working on feature: {next_feature}")
        code = self.project_gen.generate_code("React", next_feature)
        
        # Save code to file
        file_path = self.save_code_to_file(code, next_feature, project["name"])
        
        # Humanize the code
        humanized_code = self.humanizer.inject_noise(code, variable="featureData")
        self.save_humanized_code(humanized_code, file_path)
        
        # Commit changes
        self.commit_changes(project["name"], next_feature)
        
        # Update progress
        self.state.data["progress"] += 1
        
        print(f"Completed feature: {next_feature}")
    
    def create_initial_commit(self, repo, project_name, project_idea):
        """Create initial commit with project setup"""
        # Create basic project structure
        readme_content = f"# {project_name}\n\n{project_idea}\n\nBuilt by autonomous GitHub agent"
        
        with open(os.path.join(project_name, "README.md"), 'w') as f:
            f.write(readme_content)
        
        # Add and commit
        repo.index.add(["README.md"])
        repo.index.commit("initial commit: project setup")
        
        # Push to remote
        origin = repo.remotes.origin
        origin.push()
    
    def save_code_to_file(self, code, feature, project_name):
        """Save generated code to appropriate file"""
        # Determine file path based on feature type
        if "component" in feature.lower():
            file_path = os.path.join(project_name, "src", "components", self.sanitize_filename(feature) + ".jsx")
        elif "page" in feature.lower():
            file_path = os.path.join(project_name, "src", "pages", self.sanitize_filename(feature) + ".jsx")
        elif "api" in feature.lower():
            file_path = os.path.join(project_name, "src", "api", self.sanitize_filename(feature) + ".js")
        else:
            file_path = os.path.join(project_name, self.sanitize_filename(feature) + ".js")
        
        # Create directories if needed
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w') as f:
            f.write(code)
        
        return file_path
    
    def save_humanized_code(self, code, file_path):
        """Save humanized code back to file"""
        with open(file_path, 'w') as f:
            f.write(code)
    
    def commit_changes(self, project_name, feature):
        """Commit changes with humanized message"""
        repo = Repo(project_name)
        
        # Add all changes
        repo.index.add(["."])
        
        # Create commit
        message = self.humanizer.generate_commit_message()
        repo.index.commit(message)
        
        # Push to remote
        origin = repo.remotes.origin
        origin.push()
    
    def complete_project(self):
        """Mark project as complete"""
        project = self.state.data["current_project"]
        print(f"Completing project: {project['name']}")
        
        # Add completion message
        self.state.data["project_history"].append({
            "name": project["name"],
            "completion_time": datetime.now().isoformat(),
            "features_completed": self.state.data["progress"]
        })
        
        # Reset to idle
        self.state.reset()
    
    def extract_project_name(self, project_idea):
        """Extract project name from idea"""
        # Simple heuristic: take first sentence or first few words
        sentences = project_idea.split('.')
        name = sentences[0].strip() if sentences else project_idea.split()[0:3]
        return name.replace(" ", "-").lower()
    
    def extract_features(self, project_idea):
        """Extract features from project idea"""
        # Simple feature extraction - this could be improved with LLM
        features = [
            "basic UI setup",
            "main component",
            "data fetching",
            "form handling",
            "error handling"
        ]
        return features
    
    def determine_next_feature(self, project):
        """Determine next feature to work on"""
        features = project.get("features", [])
        progress = self.state.data["progress"]
        
        if progress < len(features):
            return features[progress]
        return None
    
    def sanitize_filename(self, name):
        """Sanitize filename from feature name"""
        return name.lower().replace(" ", "_").replace("/", "_")

if __name__ == "__main__":
    agent = Agent()
    try:
        agent.run()
    except Exception as e:
        print(f"Error: {e}")
        # Save state before exit
        agent.state.save()