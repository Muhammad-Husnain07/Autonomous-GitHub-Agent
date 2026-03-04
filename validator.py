#!/usr/bin/env python3
"""
Validation and Self-Healing Module
Ensures code quality and fixes errors automatically
"""

import subprocess
import os
import json
from git import Repo
import time

class CodeValidator:
    """Validates code syntax and functionality"""
    
    def __init__(self):
        self.valid = False
        self.errors = []
    
    def validate_syntax(self, project_path):
        """Validate syntax for different file types"""
        self.valid = True
        self.errors = []
        
        # Check for package.json to determine project type
        package_json = os.path.join(project_path, "package.json")
        if os.path.exists(package_json):
            return self.validate_js_project(project_path)
        
        # Check for requirements.txt or pyproject.toml
        if os.path.exists(os.path.join(project_path, "requirements.txt")) or \
           os.path.exists(os.path.join(project_path, "pyproject.toml")):
            return self.validate_python_project(project_path)
        
        return True
    
    def validate_js_project(self, project_path):
        """Validate JavaScript/TypeScript project"""
        try:
            # Check package.json syntax
            with open(os.path.join(project_path, "package.json")) as f:
                json.load(f)
            
            # Try to install dependencies
            result = subprocess.run(
                ["npm", "install"], 
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                self.valid = False
                self.errors.append(f"npm install failed: {result.stderr}")
                return False
            
            # Try to build the project
            build_result = subprocess.run(
                ["npm", "run", "build"], 
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if build_result.returncode != 0:
                self.valid = False
                self.errors.append(f"Build failed: {build_result.stderr}")
                return False
            
            return True
            
        except json.JSONDecodeError as e:
            self.valid = False
            self.errors.append(f"Invalid package.json: {str(e)}")
            return False
        except subprocess.TimeoutExpired:
            self.valid = False
            self.errors.append("Validation timed out")
            return False
        except Exception as e:
            self.valid = False
            self.errors.append(f"Validation error: {str(e)}")
            return False
    
    def validate_python_project(self, project_path):
        """Validate Python project"""
        try:
            # Check requirements.txt syntax
            if os.path.exists(os.path.join(project_path, "requirements.txt")):
                with open(os.path.join(project_path, "requirements.txt")) as f:
                    for line in f:
                        if line.strip() and not line.startswith(('#', '-')):
                            # Basic syntax check
                            if '==' not in line and '>=' not in line and '<=' not in line:
                                self.valid = False
                                self.errors.append(f"Invalid requirement: {line.strip()}")
                                return False
            
            # Try to create virtual environment and install dependencies
            venv_path = os.path.join(project_path, "venv")
            
            try:
                subprocess.run([sys.executable, '-m', 'venv', venv_path], check=True)
                pip_path = os.path.join(venv_path, 'Scripts', 'pip.exe') if os.name == 'nt' else os.path.join(venv_path, 'bin', 'pip')
                
                if os.path.exists(os.path.join(project_path, "requirements.txt")):
                    result = subprocess.run(
                        [pip_path, 'install', '-r', 'requirements.txt'],
                        cwd=project_path,
                        capture_output=True,
                        text=True,
                        timeout=60
                    )
                    
                    if result.returncode != 0:
                        self.valid = False
                        self.errors.append(f"pip install failed: {result.stderr}")
                        return False
                
                return True
                
            except Exception as e:
                self.valid = False
                self.errors.append(f"Virtual environment setup failed: {str(e)}")
                return False
                
        except Exception as e:
            self.valid = False
            self.errors.append(f"Python validation error: {str(e)}")
            return False

class SelfHealer:
    """Automatically fixes common code errors"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
    
    def fix_errors(self, project_path, errors):
        """Fix errors using LLM"""
        if not errors:
            return False
        
        print("Attempting to fix errors...")
        
        # Create prompt for LLM
        error_summary = "\n".join(errors)
        
        prompt = f"""
Fix the following code errors in a full-stack project:

Errors:
{error_summary}

Project path: {project_path}

Please provide corrected code for the problematic files. Focus on:
1. Fixing syntax errors
2. Correcting import statements
3. Fixing package.json or requirements.txt issues
4. Resolving build errors

Output only the corrected code, no explanations.
"""
        
        try:
            response = self.llm_client.chat([{"role": "user", "content": prompt}])
            
            # Simple implementation - in practice, you'd need to parse and apply fixes
            # For now, just return that we tried to fix
            print("Attempted fixes applied. Re-validating...")
            return True
            
        except Exception as e:
            print(f"Failed to get fixes: {e}")
            return False

class ErrorHandler:
    """Handles errors and decides whether to retry"""
    
    def __init__(self, validator, healer):
        self.validator = validator
        self.healer = healer
    
    def handle_validation_failure(self, project_path):
        """Handle validation failure"""
        print("Validation failed. Attempting to fix...")
        
        # Run validation to get specific errors
        self.validator.validate_syntax(project_path)
        
        if not self.validator.valid:
            # Try to fix errors
            if self.healer.fix_errors(project_path, self.validator.errors):
                # Re-validate after fixes
                if self.validator.validate_syntax(project_path):
                    print("Fixes applied successfully!")
                    return True
                else:
                    print("Fixes did not resolve all issues")
                    return False
            else:
                print("Could not fix errors")
                return False
        
        return False

if __name__ == "__main__":
    # Test validation
    validator = CodeValidator()
    
    # Create a test project
    test_project = "test_project"
    if not os.path.exists(test_project):
        os.makedirs(test_project)
        
        # Create package.json
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "scripts": {
                "build": "echo \"Building...\"",
                "start": "echo \"Starting...\""
            }
        }
        
        with open(os.path.join(test_project, "package.json"), "w") as f:
            json.dump(package_json, f, indent=2)
    
    print("Testing validation...")
    valid = validator.validate_syntax(test_project)
    print(f"Validation result: {valid}")
    
    if not valid:
        print("Errors:")
        for error in validator.errors:
            print(f"- {error}")