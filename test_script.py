#!/usr/bin/env python3
"""
Test script for webMethods.io Integration Asset Exporter

This script mocks the API responses to test the functionality of the asset exporter
without making actual API calls.
"""

import os
import json
import shutil
import unittest
from unittest.mock import patch, MagicMock

# Import the main script
import webmethods_asset_exporter

class MockResponse:
    def __init__(self, json_data, status_code=200):
        self.json_data = json_data
        self.status_code = status_code
        
    def json(self):
        return self.json_data
        
    def raise_for_status(self):
        if self.status_code != 200:
            raise Exception(f"HTTP Error: {self.status_code}")

class TestWebMethodsAssetExporter(unittest.TestCase):
    
    def setUp(self):
        # Create test directory
        os.makedirs("test_output", exist_ok=True)
        
    def tearDown(self):
        # Clean up test directory
        if os.path.exists("test_output"):
            shutil.rmtree("test_output")
    
    @patch('webmethods_asset_exporter.requests.post')
    def test_get_assets(self, mock_post):
        # Mock the API response
        mock_response = MockResponse({
            "output": {
                "workflows": ["workflow1", "workflow2"],
                "flows": ["flow1", "flow2"],
                "rest_api": [],
                "soap_api": [],
                "listener": [],
                "messaging": []
            }
        })
        mock_post.return_value = mock_response
        
        # Call the function
        result = webmethods_asset_exporter.get_assets("test-tenant", "test-project", "test-api-key")
        
        # Verify the result
        self.assertIn("output", result)
        self.assertEqual(len(result["output"]["workflows"]), 2)
        self.assertEqual(len(result["output"]["flows"]), 2)
        
        # Verify the API was called with correct parameters
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        self.assertEqual(kwargs["headers"]["X-INSTANCE-API-KEY"], "test-api-key")
    
    @patch('webmethods_asset_exporter.requests.post')
    def test_export_workflow(self, mock_post):
        # Mock the API response
        mock_response = MockResponse({"workflow": "workflow1-data"})
        mock_post.return_value = mock_response
        
        # Call the function
        result = webmethods_asset_exporter.export_workflow("test-tenant", "test-project", "workflow1", "test-api-key")
        
        # Verify the result
        self.assertEqual(result, {"workflow": "workflow1-data"})
    
    @patch('webmethods_asset_exporter.requests.post')
    def test_export_flow_service(self, mock_post):
        # Mock the API response
        mock_response = MockResponse({"flow": "flow1-data"})
        mock_post.return_value = mock_response
        
        # Call the function
        result = webmethods_asset_exporter.export_flow_service("test-tenant", "test-project", "flow1", "test-api-key")
        
        # Verify the result
        self.assertEqual(result, {"flow": "flow1-data"})
    
    @patch('webmethods_asset_exporter.requests.get')
    def test_get_configurations(self, mock_get):
        # Mock the API response
        mock_response = MockResponse({"configurations": "config-data"})
        mock_get.return_value = mock_response
        
        # Call the function
        result = webmethods_asset_exporter.get_configurations("test-tenant", "test-project", "test-api-key")
        
        # Verify the result
        self.assertEqual(result, {"configurations": "config-data"})
    
    def test_create_local_folders(self):
        # Call the function
        folders = webmethods_asset_exporter.create_local_folders("test_output")
        
        # Verify folders were created
        self.assertTrue(os.path.exists(os.path.join("test_output", "Workflow")))
        self.assertTrue(os.path.exists(os.path.join("test_output", "Flow_service")))
        self.assertTrue(os.path.exists(os.path.join("test_output", "Configurations")))
    
    def test_save_asset_locally(self):
        # Create test folder
        os.makedirs("test_output/test_folder", exist_ok=True)
        
        # Call the function
        filepath = webmethods_asset_exporter.save_asset_locally(
            "test_output/test_folder", 
            "test_file.json", 
            {"test": "data"}
        )
        
        # Verify file was created
        self.assertTrue(os.path.exists(filepath))
        
        # Verify file content
        with open(filepath, 'r') as f:
            content = json.load(f)
            self.assertEqual(content, {"test": "data"})

if __name__ == "__main__":
    unittest.main()

# Made with Bob
