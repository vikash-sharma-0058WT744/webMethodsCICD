# webMethods.io Integration Asset Exporter

This repository contains a script to export assets from a webMethods.io Integration project and organize them into folders. The script exports workflows, flow services, and configurations.

## Features

- Export workflows from webMethods.io Integration
- Export flow services from webMethods.io Integration
- Export configurations from webMethods.io Integration
- Organize assets into separate folders
- Optional GitHub repository integration
- Can be run manually or automated with GitHub Actions

## Prerequisites

- Python 3.6+
- `requests` Python package
- Git (optional, for GitHub integration)

## Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/webmethods-asset-exporter.git
   cd webmethods-asset-exporter
   ```

2. Install required packages:
   ```
   pip install requests
   ```

## Usage

### Manual Execution

Run the script with the following command:

```bash
python webmethods_asset_exporter.py \
  --tenant <tenant_name> \
  --project "<project_name>" \
  --api-key <api_key> \
  [--github-repo <username/repo> --github-token <github_token>] \
  [--output-dir <directory>]
```

Example:
```bash
python webmethods_asset_exporter.py \
  --tenant test724810.a-vir-r1.int.ipaas.automation.ibm.com \
  --project "My Project" \
  --api-key abc123 \
  --output-dir ./exported_assets
```

### GitHub Actions Automation

To use with GitHub Actions:

1. Set up the following secrets in your GitHub repository:
   - `WEBMETHODS_TENANT`: Your webMethods.io tenant name
   - `WEBMETHODS_PROJECT`: Your webMethods.io project name
   - `WEBMETHODS_API_KEY`: Your webMethods.io API key

2. The workflow will run automatically according to the schedule defined in the workflow file, or you can trigger it manually from the Actions tab.

## Folder Structure

The script creates the following folder structure:

```
Workflow/
  - workflow1.json
  - workflow2.json
  ...
Flow_service/
  - service1.json
  - service2.json
  ...
Configurations/
  - configurations.json
```

## API Reference

The script uses the following webMethods.io Integration APIs:

- List assets: `POST /apis/v1/rest/projects/<Project Name>/assets`
- Export workflow: `POST /apis/v1/rest/projects/<ProjectID>/workflows/<workflowID>/export`
- Export flow service: `POST /apis/v1/rest/projects/<ProjectID>/flows/<flow service name>/export`
- Get configurations: `GET /apis/v1/rest/projects/<ProjectID>/configurations`

For more details, refer to the [webMethods.io Integration Public APIs documentation](https://www.ibm.com/docs/en/wm-integration-ipaas?topic=references-public-apis).

## License

This project is licensed under the MIT License - see the LICENSE file for details.