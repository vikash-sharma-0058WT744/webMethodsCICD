#!/usr/bin/env python3
"""
webMethods.io Integration Asset Exporter

This script exports assets from a webMethods.io Integration project and pushes them to a GitHub repository.
Assets exported include workflows, flow services, and configurations.

Usage:
    python webmethods_asset_exporter.py --tenant <tenant_name> --project <project_name> --api-key <api_key> [--github-repo <repo_name> --github-token <token>]

Example:
    python webmethods_asset_exporter.py --tenant test724810.a-vir-r1.int.ipaas.automation.ibm.com --project "My Project" --api-key abc123 --github-repo user/repo --github-token ghp_token123

Author: AI Assistant
"""

import argparse
import json
import os
import requests
import sys
import subprocess
from pathlib import Path
from datetime import datetime

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Export webMethods.io Integration assets')
    parser.add_argument('--tenant', required=True, help='Source tenant name (e.g., test724810.a-vir-r1.int.ipaas.automation.ibm.com)')
    parser.add_argument('--project', required=True, help='Project name')
    parser.add_argument('--api-key', required=True, help='API Key (X-INSTANCE-API-KEY)')
    parser.add_argument('--github-repo', required=False, help='GitHub repository name (e.g., username/repo)')
    parser.add_argument('--github-token', required=False, help='GitHub personal access token')
    parser.add_argument('--output-dir', default='.', help='Output directory for exported assets')
    
    return parser.parse_args()

def get_assets(tenant, project, api_key):
    """Get list of all assets from the project."""
    url = f"https://{tenant}/apis/v1/rest/projects/{project}/assets"
    headers = {
        "X-INSTANCE-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error getting assets: {e}")
        sys.exit(1)

def export_workflow(tenant, project, workflow_id, api_key):
    """Export a workflow from the project."""
    url = f"https://{tenant}/apis/v1/rest/projects/{project}/workflows/{workflow_id}/export"
    headers = {
        "X-INSTANCE-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error exporting workflow {workflow_id}: {e}")
        return None

def export_flow_service(tenant, project, flow_name, api_key):
    """Export a flow service from the project."""
    url = f"https://{tenant}/apis/v1/rest/projects/{project}/flows/{flow_name}/export"
    headers = {
        "X-INSTANCE-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error exporting flow service {flow_name}: {e}")
        return None

def get_configurations(tenant, project, api_key):
    """Get configurations from the project."""
    url = f"https://{tenant}/apis/v1/rest/projects/{project}/configurations"
    headers = {
        "X-INSTANCE-API-KEY": api_key,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error getting configurations: {e}")
        return None

def create_local_folders(base_dir):
    """Create local folders for assets."""
    folders = {
        "workflow": os.path.join(base_dir, "Workflow"),
        "flow_service": os.path.join(base_dir, "Flow_service"),
        "configurations": os.path.join(base_dir, "Configurations")
    }
    
    for folder in folders.values():
        os.makedirs(folder, exist_ok=True)
    
    return folders

def save_asset_locally(folder, filename, content):
    """Save asset content to local file."""
    filepath = os.path.join(folder, filename)
    with open(filepath, 'w') as f:
        json.dump(content, f, indent=2)
    return filepath

def push_to_github(github_repo, github_token, base_dir):
    """Push exported assets to GitHub repository using git commands."""
    try:
        # Check if git is installed
        try:
            subprocess.run(["git", "--version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except (subprocess.SubprocessError, FileNotFoundError):
            print("Git is not installed or not in PATH. Skipping GitHub push.")
            return False
        
        # Set up git configuration
        repo_url = f"https://{github_token}@github.com/{github_repo}.git"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        commit_message = f"Update webMethods.io assets - {timestamp}"
        
        # Initialize git repo if not already initialized
        git_dir = os.path.join(base_dir, ".git")
        if not os.path.exists(git_dir):
            subprocess.run(["git", "init"], cwd=base_dir, check=True)
            subprocess.run(["git", "remote", "add", "origin", repo_url], cwd=base_dir, check=True)
        
        # Configure git
        subprocess.run(["git", "config", "user.email", "webmethods-exporter@example.com"], cwd=base_dir, check=True)
        subprocess.run(["git", "config", "user.name", "webMethods Asset Exporter"], cwd=base_dir, check=True)
        
        # Add files
        subprocess.run(["git", "add", "-A"], cwd=base_dir, check=True)
        
        # Commit changes
        try:
            subprocess.run(["git", "commit", "-m", commit_message], cwd=base_dir, check=True)
        except subprocess.CalledProcessError:
            # No changes to commit
            print("No changes to commit")
            return True
        
        # Push to GitHub
        subprocess.run(["git", "push", "-u", "origin", "master"], cwd=base_dir, check=True)
        
        print(f"Successfully pushed assets to GitHub repository: {github_repo}")
        return True
    except subprocess.SubprocessError as e:
        print(f"Error pushing to GitHub: {e}")
        print("Skipping GitHub push. Files are still saved locally.")
        return False

def main():
    """Main function to export assets and push to GitHub."""
    args = parse_arguments()
    
    print(f"Exporting assets from {args.tenant} project: {args.project}")
    
    # Get list of assets
    assets = get_assets(args.tenant, args.project, args.api_key)
    if not assets or 'output' not in assets:
        print("No assets found or error in response")
        sys.exit(1)
    
    # Create local folders
    folders = create_local_folders(args.output_dir)
    exported_files = []
    
    # Export workflows
    if 'workflows' in assets['output'] and assets['output']['workflows']:
        print(f"Found {len(assets['output']['workflows'])} workflows")
        for workflow_id in assets['output']['workflows']:
            print(f"Exporting workflow: {workflow_id}")
            workflow_data = export_workflow(args.tenant, args.project, workflow_id, args.api_key)
            if workflow_data:
                filename = f"{workflow_id}.json"
                local_path = save_asset_locally(folders["workflow"], filename, workflow_data)
                exported_files.append(local_path)
    
    # Export flow services
    if 'flows' in assets['output'] and assets['output']['flows']:
        print(f"Found {len(assets['output']['flows'])} flow services")
        for flow_name in assets['output']['flows']:
            print(f"Exporting flow service: {flow_name}")
            flow_data = export_flow_service(args.tenant, args.project, flow_name, args.api_key)
            if flow_data:
                filename = f"{flow_name}.json"
                local_path = save_asset_locally(folders["flow_service"], filename, flow_data)
                exported_files.append(local_path)
    
    # Export configurations
    print("Exporting configurations")
    config_data = get_configurations(args.tenant, args.project, args.api_key)
    if config_data:
        filename = "configurations.json"
        local_path = save_asset_locally(folders["configurations"], filename, config_data)
        exported_files.append(local_path)
    
    # Push to GitHub if requested
    if args.github_repo and args.github_token and exported_files:
        print(f"Pushing {len(exported_files)} files to GitHub repository: {args.github_repo}")
        push_to_github(args.github_repo, args.github_token, args.output_dir)
    elif exported_files:
        print(f"Exported {len(exported_files)} files locally. GitHub push skipped (no repo/token provided).")
    else:
        print("No files exported")

if __name__ == "__main__":
    main()

# Made with Bob
