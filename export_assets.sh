#!/bin/bash
# Script to export webMethods.io Integration assets

# Check if required environment variables are set
if [ -z "$WEBMETHODS_TENANT" ] || [ -z "$WEBMETHODS_PROJECT" ] || [ -z "$WEBMETHODS_API_KEY" ]; then
  echo "Error: Required environment variables not set."
  echo "Please set the following environment variables:"
  echo "  WEBMETHODS_TENANT: Your webMethods.io tenant name"
  echo "  WEBMETHODS_PROJECT: Your webMethods.io project name"
  echo "  WEBMETHODS_API_KEY: Your webMethods.io API key"
  echo ""
  echo "Optional environment variables:"
  echo "  GITHUB_REPO: GitHub repository name (e.g., username/repo)"
  echo "  GITHUB_TOKEN: GitHub personal access token"
  echo "  OUTPUT_DIR: Directory to store exported assets (default: current directory)"
  exit 1
fi

# Set default output directory if not specified
OUTPUT_DIR=${OUTPUT_DIR:-.}

# Install dependencies if needed
if ! pip show requests > /dev/null 2>&1; then
  echo "Installing required Python packages..."
  pip install -r requirements.txt
fi

# Build command with optional parameters
CMD="python webmethods_asset_exporter.py --tenant \"$WEBMETHODS_TENANT\" --project \"$WEBMETHODS_PROJECT\" --api-key \"$WEBMETHODS_API_KEY\" --output-dir \"$OUTPUT_DIR\""

# Add GitHub parameters if provided
if [ ! -z "$GITHUB_REPO" ] && [ ! -z "$GITHUB_TOKEN" ]; then
  CMD="$CMD --github-repo \"$GITHUB_REPO\" --github-token \"$GITHUB_TOKEN\""
fi

# Run the command
echo "Executing: $CMD"
eval $CMD

# Made with Bob
