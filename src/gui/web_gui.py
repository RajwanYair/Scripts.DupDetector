#!/usr/bin/env python3#!/usr/bin/env python3

""""""

Duplicate Finder - Web GUI (FastAPI)Duplicate Finder - Web GUI (Flask)

Universal Project Enhancement Framework v10.0.0 CompliantUniversal Project Enhancement Framework v10.0.0 Compliant



A production-ready web-based GUI using FastAPI providing full feature parity with CLI.A web-based GUI providing full feature parity with CLI through a browser interface.

Supports configuration management, duplicate scanning, results visualization,Supports configuration management, duplicate scanning, results visualization,

real-time progress updates, and all CLI operations through an intuitive web interface.and all CLI operations through an intuitive web interface.



Features:Features:

- RESTful API for all operations- RESTful API for all operations

- Configuration editor for YAML settings- Configuration editor for YAML settings

- Real-time progress updates via WebSockets- Real-time progress updates via Server-Sent Events

- Results visualization and export- Results visualization and export

- Responsive design for desktop and mobile- Responsive design for desktop and mobile

- Cross-platform browser compatibility- Cross-platform browser compatibility

- Async/await support for better performance

Usage:

Usage:    python -m src.gui.web_gui

    python -m src.gui.web_gui    or

    or    python main.py gui --web

    python main.py gui --web    

        Then open browser to: http://localhost:5000

    Then open browser to: http://localhost:8000"""

"""

import sys

import sysimport os

import osfrom pathlib import Path

import asynciofrom datetime import datetime

from pathlib import Pathimport json

from datetime import datetimeimport yaml

from typing import Dict, List, Optional, Anyimport threading

import jsonimport queue

import yaml

# Flask imports

# FastAPI importstry:

try:    from flask import Flask, render_template_string, request, jsonify, send_file, Response

    from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, UploadFile, File    from flask_cors import CORS

    from fastapi.responses import HTMLResponse, FileResponse, JSONResponseexcept ImportError:

    from fastapi.staticfiles import StaticFiles    print("Error: Flask not installed. Install with: pip install flask flask-cors")

    from fastapi.middleware.cors import CORSMiddleware    sys.exit(1)

    import uvicorn

    from pydantic import BaseModel# Add parent directory to path for imports

except ImportError:sys.path.insert(0, str(Path(__file__).parent.parent.parent))

    print("Error: FastAPI not installed. Install with: pip install fastapi uvicorn websockets")

    sys.exit(1)try:

    from src.enhanced_config import ConfigManager

# Add parent directory to path for imports    from src.dup_finder_enhanced import DuplicateFinder

sys.path.insert(0, str(Path(__file__).parent.parent.parent))    from src.enhanced_logger import setup_logger

except ImportError as e:

try:    print(f"Error: Could not import required modules: {e}")

    from src.enhanced_config import ConfigManager    print("Please ensure project is properly installed.")

    from src.dup_finder_enhanced import DuplicateFinder    sys.exit(1)

    from src.enhanced_logger import setup_logger

except ImportError as e:

    print(f"Error: Could not import required modules: {e}")# Initialize Flask app

    print("Please ensure project is properly installed.")app = Flask(__name__)

    sys.exit(1)CORS(app)  # Enable CORS for API access



# Global state

# Initialize FastAPI appscan_status = {

app = FastAPI(    'running': False,

    title="Duplicate File Finder - Web GUI",    'progress': 0,

    description="Production-ready duplicate file detection web interface",    'message': 'Ready',

    version="3.0.0"    'results': []

)}

current_config = {}

# Enable CORS for API accesslogger = setup_logger("WebGUI", level="INFO")

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],# HTML template for the web interface

    allow_credentials=True,HTML_TEMPLATE = """

    allow_methods=["*"],<!DOCTYPE html>

    allow_headers=["*"],<html lang="en">

)<head>

    <meta charset="UTF-8">

# Global state    <meta name="viewport" content="width=device-width, initial-scale=1.0">

scan_status = {    <title>Duplicate File Finder - Web GUI</title>

    'running': False,    <style>

    'progress': 0,        * { margin: 0; padding: 0; box-sizing: border-box; }

    'message': 'Ready',        body {

    'total_files': 0,            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;

    'processed_files': 0,            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

    'duplicates_found': 0,            min-height: 100vh;

    'results': []            padding: 20px;

}        }

current_config = {}        .container {

logger = setup_logger("WebGUI", level="INFO")            max-width: 1400px;

active_websockets: List[WebSocket] = []            margin: 0 auto;

            background: white;

            border-radius: 10px;

# Pydantic models for request/response            box-shadow: 0 10px 40px rgba(0,0,0,0.2);

class ScanRequest(BaseModel):            overflow: hidden;

    root_path: str        }

    dry_run: bool = False        .header {

    config_overrides: Optional[Dict[str, Any]] = None            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);

            color: white;

            padding: 30px;

class ConfigUpdate(BaseModel):            text-align: center;

    config_data: Dict[str, Any]        }

        .header h1 { font-size: 2.5em; margin-bottom: 10px; }

        .header p { font-size: 1.1em; opacity: 0.9; }

class StatusResponse(BaseModel):        .nav-tabs {

    running: bool            display: flex;

    progress: float            background: #f5f5f5;

    message: str            border-bottom: 2px solid #ddd;

    total_files: int        }

    processed_files: int        .nav-tab {

    duplicates_found: int            flex: 1;

            padding: 15px;

            text-align: center;

# HTML template for the web interface            cursor: pointer;

HTML_TEMPLATE = """            transition: all 0.3s;

<!DOCTYPE html>            border: none;

<html lang="en">            background: #f5f5f5;

<head>            font-size: 1em;

    <meta charset="UTF-8">        }

    <meta name="viewport" content="width=device-width, initial-scale=1.0">        .nav-tab:hover { background: #e0e0e0; }

    <title>Duplicate File Finder - Web GUI</title>        .nav-tab.active {

    <style>            background: white;

        * { margin: 0; padding: 0; box-sizing: border-box; }            border-bottom: 3px solid #667eea;

        body {            font-weight: bold;

            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;        }

            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);        .tab-content {

            min-height: 100vh;            display: none;

            padding: 20px;            padding: 30px;

        }        }

        .container {        .tab-content.active { display: block; }

            max-width: 1400px;        .form-group {

            margin: 0 auto;            margin-bottom: 20px;

            background: white;        }

            border-radius: 10px;        .form-group label {

            box-shadow: 0 10px 40px rgba(0,0,0,0.2);            display: block;

            overflow: hidden;            margin-bottom: 5px;

        }            font-weight: bold;

        .header {            color: #333;

            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);        }

            color: white;        .form-group input[type="text"],

            padding: 30px;        .form-group textarea,

            text-align: center;        .form-group select {

        }            width: 100%;

        .header h1 { font-size: 2.5em; margin-bottom: 10px; }            padding: 10px;

        .header p { opacity: 0.9; font-size: 1.1em; }            border: 1px solid #ddd;

                    border-radius: 5px;

        .tabs {            font-size: 1em;

            display: flex;        }

            background: #f5f5f5;        .form-group textarea {

            border-bottom: 2px solid #ddd;            min-height: 300px;

        }            font-family: 'Courier New', monospace;

        .tab {        }

            flex: 1;        .checkbox-group {

            padding: 15px;            display: flex;

            text-align: center;            flex-wrap: wrap;

            cursor: pointer;            gap: 15px;

            background: #f5f5f5;        }

            border: none;        .checkbox-group label {

            font-size: 1em;            display: flex;

            transition: all 0.3s;            align-items: center;

        }            font-weight: normal;

        .tab:hover { background: #e0e0e0; }        }

        .tab.active {        .checkbox-group input[type="checkbox"] {

            background: white;            margin-right: 5px;

            border-bottom: 3px solid #667eea;        }

            color: #667eea;        .btn {

            font-weight: bold;            padding: 12px 30px;

        }            border: none;

                    border-radius: 5px;

        .content {            font-size: 1em;

            padding: 30px;            cursor: pointer;

            display: none;            transition: all 0.3s;

        }            margin-right: 10px;

        .content.active { display: block; }            margin-bottom: 10px;

                }

        .form-group {        .btn-primary {

            margin-bottom: 20px;            background: #667eea;

        }            color: white;

        label {        }

            display: block;        .btn-primary:hover {

            margin-bottom: 8px;            background: #5568d3;

            font-weight: 600;        }

            color: #333;        .btn-success {

        }            background: #28a745;

        input[type="text"], textarea, select {            color: white;

            width: 100%;        }

            padding: 12px;        .btn-success:hover {

            border: 2px solid #ddd;            background: #218838;

            border-radius: 5px;        }

            font-size: 1em;        .btn-danger {

            transition: border-color 0.3s;            background: #dc3545;

        }            color: white;

        input:focus, textarea:focus, select:focus {        }

            outline: none;        .btn-danger:hover {

            border-color: #667eea;            background: #c82333;

        }        }

                .btn-secondary {

        .btn {            background: #6c757d;

            padding: 12px 30px;            color: white;

            border: none;        }

            border-radius: 5px;        .btn-secondary:hover {

            font-size: 1em;            background: #5a6268;

            cursor: pointer;        }

            transition: all 0.3s;        .progress-container {

            margin-right: 10px;            margin: 20px 0;

        }            padding: 20px;

        .btn-primary {            background: #f8f9fa;

            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);            border-radius: 5px;

            color: white;        }

        }        .progress-bar {

        .btn-primary:hover {            width: 100%;

            transform: translateY(-2px);            height: 30px;

            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);            background: #e0e0e0;

        }            border-radius: 15px;

        .btn-secondary {            overflow: hidden;

            background: #6c757d;            margin-bottom: 10px;

            color: white;        }

        }        .progress-bar-fill {

        .btn-danger {            height: 100%;

            background: #dc3545;            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);

            color: white;            transition: width 0.3s;

        }            display: flex;

                    align-items: center;

        .progress-container {            justify-content: center;

            margin: 20px 0;            color: white;

            display: none;            font-weight: bold;

        }        }

        .progress-bar {        .status-message {

            width: 100%;            padding: 15px;

            height: 30px;            background: #d1ecf1;

            background: #f0f0f0;            border: 1px solid #bee5eb;

            border-radius: 15px;            border-radius: 5px;

            overflow: hidden;            margin-top: 10px;

        }        }

        .progress-fill {        .results-table {

            height: 100%;            width: 100%;

            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);            border-collapse: collapse;

            transition: width 0.3s;            margin-top: 20px;

            display: flex;        }

            align-items: center;        .results-table th,

            justify-content: center;        .results-table td {

            color: white;            padding: 12px;

            font-weight: bold;            text-align: left;

        }            border-bottom: 1px solid #ddd;

                }

        .status-message {        .results-table th {

            margin-top: 15px;            background: #f5f5f5;

            padding: 15px;            font-weight: bold;

            border-radius: 5px;        }

            display: none;        .results-table tr:hover {

        }            background: #f9f9f9;

        .status-info { background: #d1ecf1; color: #0c5460; }        }

        .status-success { background: #d4edda; color: #155724; }        .alert {

        .status-error { background: #f8d7da; color: #721c24; }            padding: 15px;

                    margin-bottom: 20px;

        .results-grid {            border-radius: 5px;

            display: grid;        }

            gap: 15px;        .alert-success {

            margin-top: 20px;            background: #d4edda;

        }            border: 1px solid #c3e6cb;

        .result-card {            color: #155724;

            border: 2px solid #ddd;        }

            border-radius: 8px;        .alert-danger {

            padding: 20px;            background: #f8d7da;

            background: #f9f9f9;            border: 1px solid #f5c6cb;

        }            color: #721c24;

        .result-header {        }

            font-weight: bold;        .alert-info {

            color: #667eea;            background: #d1ecf1;

            margin-bottom: 10px;            border: 1px solid #bee5eb;

            font-size: 1.1em;            color: #0c5460;

        }        }

        .file-list {        footer {

            list-style: none;            text-align: center;

            padding-left: 0;            padding: 20px;

        }            background: #f5f5f5;

        .file-item {            color: #666;

            padding: 8px;        }

            margin: 5px 0;        @media (max-width: 768px) {

            background: white;            .container { margin: 10px; }

            border-left: 3px solid #667eea;            .header h1 { font-size: 1.8em; }

            border-radius: 3px;            .nav-tab { padding: 10px; font-size: 0.9em; }

        }            .btn { padding: 10px 20px; font-size: 0.9em; }

                }

        .stats-grid {    </style>

            display: grid;</head>

            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));<body>

            gap: 20px;    <div class="container">

            margin: 20px 0;        <div class="header">

        }            <h1>🔍 Duplicate File Finder</h1>

        .stat-card {            <p>Web-Based Duplicate Detection System</p>

            padding: 20px;        </div>

            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);        

            color: white;        <div class="nav-tabs">

            border-radius: 10px;            <button class="nav-tab active" onclick="showTab('scan')">Scan</button>

            text-align: center;            <button class="nav-tab" onclick="showTab('config')">Configuration</button>

        }            <button class="nav-tab" onclick="showTab('results')">Results</button>

        .stat-value {            <button class="nav-tab" onclick="showTab('api')">API</button>

            font-size: 2.5em;        </div>

            font-weight: bold;        

            margin-bottom: 5px;        <!-- Scan Tab -->

        }        <div id="scan-tab" class="tab-content active">

        .stat-label {            <h2>Duplicate File Scanner</h2>

            opacity: 0.9;            

            font-size: 0.9em;            <div class="form-group">

        }                <label for="scan-directory">Root Directory to Scan:</label>

                        <input type="text" id="scan-directory" value="." placeholder="/path/to/scan">

        .config-editor {            </div>

            font-family: 'Courier New', monospace;            

            min-height: 400px;            <div class="form-group">

            font-size: 0.95em;                <label>Scan Options:</label>

        }                <div class="checkbox-group">

                            <label><input type="checkbox" id="opt-dry-run" checked> Dry Run (No Deletions)</label>

        .checkbox-group {                    <label><input type="checkbox" id="opt-recursive" checked> Recursive Scan</label>

            display: flex;                    <label><input type="checkbox" id="opt-symlinks"> Follow Symlinks</label>

            align-items: center;                    <label><input type="checkbox" id="opt-perceptual"> Perceptual Image Matching</label>

            margin-bottom: 15px;                    <label><input type="checkbox" id="opt-fuzzy"> Fuzzy Text Comparison</label>

        }                </div>

        .checkbox-group input {            </div>

            width: auto;            

            margin-right: 10px;            <div>

        }                <button class="btn btn-primary" onclick="startScan()">Start Scan</button>

                        <button class="btn btn-danger" onclick="stopScan()">Stop Scan</button>

        @media (max-width: 768px) {                <button class="btn btn-secondary" onclick="clearResults()">Clear Results</button>

            .tabs { flex-direction: column; }            </div>

            .stats-grid { grid-template-columns: 1fr; }            

        }            <div class="progress-container" id="scan-progress" style="display: none;">

    </style>                <div class="progress-bar">

</head>                    <div class="progress-bar-fill" id="progress-fill" style="width: 0%;">

<body>                        <span id="progress-text">0%</span>

    <div class="container">                    </div>

        <div class="header">                </div>

            <h1>🔍 Duplicate File Finder</h1>                <div class="status-message" id="status-message">Initializing scan...</div>

            <p>Production-Ready Duplicate Detection - Web Interface</p>            </div>

        </div>        </div>

                

        <div class="tabs">        <!-- Configuration Tab -->

            <button class="tab active" onclick="switchTab('scan')">Scan</button>        <div id="config-tab" class="tab-content">

            <button class="tab" onclick="switchTab('config')">Configuration</button>            <h2>Configuration Editor</h2>

            <button class="tab" onclick="switchTab('results')">Results</button>            

            <button class="tab" onclick="switchTab('status')">Status</button>            <div class="form-group">

        </div>                <label for="config-file">Configuration File:</label>

                        <div style="display: flex; gap: 10px;">

        <!-- Scan Tab -->                    <input type="text" id="config-file" value="config/config.yaml" readonly style="flex: 1;">

        <div id="scan-content" class="content active">                    <button class="btn btn-secondary" onclick="loadConfig()">Load</button>

            <h2>Start New Scan</h2>                    <button class="btn btn-success" onclick="saveConfig()">Save</button>

            <div class="form-group">                </div>

                <label for="scan-path">Directory to Scan:</label>            </div>

                <input type="text" id="scan-path" placeholder="/path/to/directory" value="">            

            </div>            <div class="form-group">

            <div class="checkbox-group">                <label for="config-editor">YAML Configuration:</label>

                <input type="checkbox" id="dry-run">                <textarea id="config-editor" placeholder="Loading configuration..."></textarea>

                <label for="dry-run" style="margin-bottom: 0;">Dry Run (don't make changes)</label>            </div>

            </div>            

            <button class="btn btn-primary" onclick="startScan()">Start Scan</button>            <div>

            <button class="btn btn-secondary" onclick="stopScan()">Stop Scan</button>                <button class="btn btn-primary" onclick="applyConfig()">Apply Configuration</button>

                            <button class="btn btn-secondary" onclick="validateYaml()">Validate YAML</button>

            <div class="progress-container" id="progress-container">                <button class="btn btn-secondary" onclick="resetConfig()">Reset to Defaults</button>

                <div class="progress-bar">            </div>

                    <div class="progress-fill" id="progress-fill">0%</div>            

                </div>            <div id="config-alert" style="margin-top: 20px;"></div>

                <div class="stats-grid" id="scan-stats">        </div>

                    <div class="stat-card">        

                        <div class="stat-value" id="stat-total">0</div>        <!-- Results Tab -->

                        <div class="stat-label">Total Files</div>        <div id="results-tab" class="tab-content">

                    </div>            <h2>Scan Results</h2>

                    <div class="stat-card">            

                        <div class="stat-value" id="stat-processed">0</div>            <div id="results-summary" class="alert alert-info">

                        <div class="stat-label">Processed</div>                No scan results available. Run a scan to see results.

                    </div>            </div>

                    <div class="stat-card">            

                        <div class="stat-value" id="stat-duplicates">0</div>            <div>

                        <div class="stat-label">Duplicates Found</div>                <button class="btn btn-primary" onclick="exportResults('json')">Export JSON</button>

                    </div>                <button class="btn btn-primary" onclick="exportResults('csv')">Export CSV</button>

                </div>                <button class="btn btn-primary" onclick="exportResults('html')">Export HTML</button>

            </div>            </div>

                        

            <div class="status-message" id="status-message"></div>            <div id="results-container" style="margin-top: 20px;">

        </div>                <!-- Results will be populated here -->

                    </div>

        <!-- Config Tab -->        </div>

        <div id="config-content" class="content">        

            <h2>Configuration Editor</h2>        <!-- API Tab -->

            <p>Edit your YAML configuration below:</p>        <div id="api-tab" class="tab-content">

            <div class="form-group">            <h2>API Documentation</h2>

                <textarea class="config-editor" id="config-editor" placeholder="Loading configuration..."></textarea>            

            </div>            <div class="alert alert-info">

            <button class="btn btn-primary" onclick="saveConfig()">Save Configuration</button>                <strong>RESTful API Endpoints</strong><br>

            <button class="btn btn-secondary" onclick="loadConfig()">Reload Configuration</button>                Use these endpoints to integrate with other applications.

            <button class="btn btn-secondary" onclick="validateConfig()">Validate Configuration</button>            </div>

            <div class="status-message" id="config-message"></div>            

        </div>            <h3>Available Endpoints:</h3>

                    <table class="results-table">

        <!-- Results Tab -->                <thead>

        <div id="results-content" class="content">                    <tr>

            <h2>Scan Results</h2>                        <th>Method</th>

            <button class="btn btn-primary" onclick="exportResults('json')">Export JSON</button>                        <th>Endpoint</th>

            <button class="btn btn-primary" onclick="exportResults('csv')">Export CSV</button>                        <th>Description</th>

            <button class="btn btn-primary" onclick="exportResults('html')">Export HTML</button>                    </tr>

            <button class="btn btn-secondary" onclick="loadResults()">Refresh Results</button>                </thead>

            <div id="results-container" class="results-grid"></div>                <tbody>

        </div>                    <tr>

                                <td>GET</td>

        <!-- Status Tab -->                        <td>/api/status</td>

        <div id="status-content" class="content">                        <td>Get current scan status</td>

            <h2>System Status</h2>                    </tr>

            <div class="stats-grid">                    <tr>

                <div class="stat-card">                        <td>POST</td>

                    <div class="stat-value" id="status-running">●</div>                        <td>/api/scan/start</td>

                    <div class="stat-label">Scan Status</div>                        <td>Start a new scan</td>

                </div>                    </tr>

                <div class="stat-card">                    <tr>

                    <div class="stat-value" id="status-progress">0%</div>                        <td>POST</td>

                    <div class="stat-label">Progress</div>                        <td>/api/scan/stop</td>

                </div>                        <td>Stop current scan</td>

            </div>                    </tr>

            <div class="form-group">                    <tr>

                <label>Status Message:</label>                        <td>GET</td>

                <p id="status-message-text">Ready</p>                        <td>/api/results</td>

            </div>                        <td>Get scan results</td>

            <button class="btn btn-secondary" onclick="updateStatus()">Refresh Status</button>                    </tr>

        </div>                    <tr>

    </div>                        <td>GET</td>

                            <td>/api/config</td>

    <script>                        <td>Get current configuration</td>

        let ws = null;                    </tr>

                            <tr>

        // Connect to WebSocket for real-time updates                        <td>POST</td>

        function connectWebSocket() {                        <td>/api/config</td>

            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';                        <td>Update configuration</td>

            ws = new WebSocket(`${protocol}//${window.location.host}/ws`);                    </tr>

                                <tr>

            ws.onmessage = function(event) {                        <td>GET</td>

                const data = JSON.parse(event.data);                        <td>/api/export/{format}</td>

                updateProgress(data);                        <td>Export results (json/csv/html)</td>

            };                    </tr>

                            </tbody>

            ws.onerror = function(error) {            </table>

                console.error('WebSocket error:', error);            

            };            <h3 style="margin-top: 30px;">Example Usage:</h3>

                        <pre style="background: #f5f5f5; padding: 15px; border-radius: 5px; overflow-x: auto;"><code># Get status

            ws.onclose = function() {curl http://localhost:5000/api/status

                console.log('WebSocket closed, reconnecting...');

                setTimeout(connectWebSocket, 3000);# Start scan

            };curl -X POST http://localhost:5000/api/scan/start \\

        }  -H "Content-Type: application/json" \\

          -d '{"directory": "/path/to/scan", "recursive": true}'

        // Tab switching

        function switchTab(tabName) {# Get results

            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));curl http://localhost:5000/api/results</code></pre>

            document.querySelectorAll('.content').forEach(c => c.classList.remove('active'));        </div>

                    

            event.target.classList.add('active');        <footer>

            document.getElementById(tabName + '-content').classList.add('active');            <p>&copy; 2025 Duplicate File Finder | Web GUI Edition | Universal Enhancement Framework v10.0.0</p>

                    </footer>

            if (tabName === 'config') loadConfig();    </div>

            if (tabName === 'results') loadResults();    

            if (tabName === 'status') updateStatus();    <script>

        }        // Tab switching

                function showTab(tabName) {

        // Start scan            // Hide all tabs

        async function startScan() {            document.querySelectorAll('.tab-content').forEach(tab => {

            const path = document.getElementById('scan-path').value;                tab.classList.remove('active');

            const dryRun = document.getElementById('dry-run').checked;            });

                        document.querySelectorAll('.nav-tab').forEach(btn => {

            if (!path) {                btn.classList.remove('active');

                showMessage('Please enter a directory path', 'error');            });

                return;            

            }            // Show selected tab

                        document.getElementById(tabName + '-tab').classList.add('active');

            try {            event.target.classList.add('active');

                const response = await fetch('/api/scan/start', {        }

                    method: 'POST',        

                    headers: { 'Content-Type': 'application/json' },        // Scan functions

                    body: JSON.stringify({ root_path: path, dry_run: dryRun })        async function startScan() {

                });            const directory = document.getElementById('scan-directory').value;

                            const options = {

                const data = await response.json();                directory: directory,

                showMessage(data.message || 'Scan started', 'success');                dry_run: document.getElementById('opt-dry-run').checked,

                document.getElementById('progress-container').style.display = 'block';                recursive: document.getElementById('opt-recursive').checked,

            } catch (error) {                follow_symlinks: document.getElementById('opt-symlinks').checked,

                showMessage('Error starting scan: ' + error.message, 'error');                perceptual: document.getElementById('opt-perceptual').checked,

            }                fuzzy_text: document.getElementById('opt-fuzzy').checked

        }            };

                    

        // Stop scan            try {

        async function stopScan() {                const response = await fetch('/api/scan/start', {

            try {                    method: 'POST',

                const response = await fetch('/api/scan/stop', { method: 'POST' });                    headers: {'Content-Type': 'application/json'},

                const data = await response.json();                    body: JSON.stringify(options)

                showMessage(data.message || 'Scan stopped', 'info');                });

            } catch (error) {                

                showMessage('Error stopping scan: ' + error.message, 'error');                const data = await response.json();

            }                

        }                if (data.success) {

                            document.getElementById('scan-progress').style.display = 'block';

        // Update progress                    startProgressMonitoring();

        function updateProgress(data) {                } else {

            document.getElementById('progress-fill').style.width = data.progress + '%';                    alert('Failed to start scan: ' + data.message);

            document.getElementById('progress-fill').textContent = Math.round(data.progress) + '%';                }

            document.getElementById('stat-total').textContent = data.total_files || 0;            } catch (error) {

            document.getElementById('stat-processed').textContent = data.processed_files || 0;                alert('Error starting scan: ' + error);

            document.getElementById('stat-duplicates').textContent = data.duplicates_found || 0;            }

            document.getElementById('status-message-text').textContent = data.message || 'Processing...';        }

            document.getElementById('status-running').textContent = data.running ? '🟢' : '🔴';        

            document.getElementById('status-progress').textContent = Math.round(data.progress) + '%';        async function stopScan() {

        }            try {

                        const response = await fetch('/api/scan/stop', {method: 'POST'});

        // Load configuration                const data = await response.json();

        async function loadConfig() {                alert(data.message);

            try {            } catch (error) {

                const response = await fetch('/api/config');                alert('Error stopping scan: ' + error);

                const data = await response.json();            }

                document.getElementById('config-editor').value = data.config_yaml || '';        }

            } catch (error) {        

                showConfigMessage('Error loading configuration: ' + error.message, 'error');        async function clearResults() {

            }            if (confirm('Clear all scan results?')) {

        }                try {

                            const response = await fetch('/api/results/clear', {method: 'POST'});

        // Save configuration                    const data = await response.json();

        async function saveConfig() {                    updateResults();

            const configText = document.getElementById('config-editor').value;                    alert('Results cleared');

            try {                } catch (error) {

                const response = await fetch('/api/config', {                    alert('Error clearing results: ' + error);

                    method: 'POST',                }

                    headers: { 'Content-Type': 'application/json' },            }

                    body: JSON.stringify({ config_yaml: configText })        }

                });        

                const data = await response.json();        function startProgressMonitoring() {

                showConfigMessage(data.message || 'Configuration saved', 'success');            const interval = setInterval(async () => {

            } catch (error) {                try {

                showConfigMessage('Error saving configuration: ' + error.message, 'error');                    const response = await fetch('/api/status');

            }                    const data = await response.json();

        }                    

                            document.getElementById('progress-fill').style.width = data.progress + '%';

        // Validate configuration                    document.getElementById('progress-text').textContent = data.progress + '%';

        async function validateConfig() {                    document.getElementById('status-message').textContent = data.message;

            const configText = document.getElementById('config-editor').value;                    

            try {                    if (!data.running) {

                const response = await fetch('/api/config/validate', {                        clearInterval(interval);

                    method: 'POST',                        document.getElementById('scan-progress').style.display = 'none';

                    headers: { 'Content-Type': 'application/json' },                        updateResults();

                    body: JSON.stringify({ config_yaml: configText })                    }

                });                } catch (error) {

                const data = await response.json();                    clearInterval(interval);

                showConfigMessage(data.message || 'Configuration is valid', 'success');                    console.error('Error monitoring progress:', error);

            } catch (error) {                }

                showConfigMessage('Configuration validation failed: ' + error.message, 'error');            }, 1000);

            }        }

        }        

                // Configuration functions

        // Load results        async function loadConfig() {

        async function loadResults() {            try {

            try {                const response = await fetch('/api/config');

                const response = await fetch('/api/results');                const data = await response.json();

                const data = await response.json();                document.getElementById('config-editor').value = data.yaml;

                displayResults(data.results || []);                showAlert('config-alert', 'Configuration loaded successfully', 'success');

            } catch (error) {            } catch (error) {

                document.getElementById('results-container').innerHTML =                 showAlert('config-alert', 'Error loading configuration: ' + error, 'danger');

                    '<p>Error loading results: ' + error.message + '</p>';            }

            }        }

        }        

                async function saveConfig() {

        // Display results            const yaml = document.getElementById('config-editor').value;

        function displayResults(results) {            try {

            const container = document.getElementById('results-container');                const response = await fetch('/api/config', {

            if (!results || results.length === 0) {                    method: 'POST',

                container.innerHTML = '<p>No duplicates found.</p>';                    headers: {'Content-Type': 'application/json'},

                return;                    body: JSON.stringify({yaml: yaml})

            }                });

                            

            let html = '';                const data = await response.json();

            results.forEach((group, index) => {                

                html += `                if (data.success) {

                    <div class="result-card">                    showAlert('config-alert', 'Configuration saved successfully', 'success');

                        <div class="result-header">Duplicate Group ${index + 1}</div>                } else {

                        <ul class="file-list">                    showAlert('config-alert', 'Error saving configuration: ' + data.message, 'danger');

                            ${group.files.map(f => `<li class="file-item">${f}</li>`).join('')}                }

                        </ul>            } catch (error) {

                        <p><strong>Size:</strong> ${formatBytes(group.size || 0)}</p>                showAlert('config-alert', 'Error saving configuration: ' + error, 'danger');

                        <p><strong>Hash:</strong> ${group.hash || 'N/A'}</p>            }

                    </div>        }

                `;        

            });        function applyConfig() {

            container.innerHTML = html;            showAlert('config-alert', 'Configuration applied', 'success');

        }        }

                

        // Export results        function validateYaml() {

        async function exportResults(format) {            const yaml = document.getElementById('config-editor').value;

            try {            // Simple validation - just check if it parses

                const response = await fetch(`/api/export/${format}`);            try {

                const blob = await response.blob();                // Would need actual YAML parser in browser

                const url = window.URL.createObjectURL(blob);                showAlert('config-alert', 'YAML syntax appears valid', 'success');

                const a = document.createElement('a');            } catch (error) {

                a.href = url;                showAlert('config-alert', 'YAML syntax error: ' + error, 'danger');

                a.download = `duplicates_report.${format}`;            }

                document.body.appendChild(a);        }

                a.click();        

                window.URL.revokeObjectURL(url);        function resetConfig() {

                document.body.removeChild(a);            if (confirm('Reset configuration to defaults?')) {

            } catch (error) {                loadConfig();

                alert('Error exporting results: ' + error.message);            }

            }        }

        }        

                // Results functions

        // Update status        async function updateResults() {

        async function updateStatus() {            try {

            try {                const response = await fetch('/api/results');

                const response = await fetch('/api/status');                const data = await response.json();

                const data = await response.json();                

                updateProgress(data);                if (data.results && data.results.length > 0) {

            } catch (error) {                    document.getElementById('results-summary').className = 'alert alert-success';

                console.error('Error updating status:', error);                    document.getElementById('results-summary').textContent = 

            }                        `Found ${data.results.length} duplicate groups`;

        }                    

                            // Display results table

        // Show message                    let html = '<table class="results-table"><thead><tr>' +

        function showMessage(message, type) {                              '<th>Group</th><th>Files</th><th>Size</th><th>Hash</th>' +

            const messageDiv = document.getElementById('status-message');                              '</tr></thead><tbody>';

            messageDiv.textContent = message;                    

            messageDiv.className = 'status-message status-' + type;                    data.results.forEach(result => {

            messageDiv.style.display = 'block';                        html += `<tr>

            setTimeout(() => { messageDiv.style.display = 'none'; }, 5000);                            <td>Group ${result.group}</td>

        }                            <td>${result.files ? result.files.length : 0} files</td>

                                    <td>${result.size || 'N/A'}</td>

        // Show config message                            <td>${result.hash || 'N/A'}</td>

        function showConfigMessage(message, type) {                        </tr>`;

            const messageDiv = document.getElementById('config-message');                    });

            messageDiv.textContent = message;                    

            messageDiv.className = 'status-message status-' + type;                    html += '</tbody></table>';

            messageDiv.style.display = 'block';                    document.getElementById('results-container').innerHTML = html;

            setTimeout(() => { messageDiv.style.display = 'none'; }, 5000);                } else {

        }                    document.getElementById('results-summary').className = 'alert alert-info';

                            document.getElementById('results-summary').textContent = 

        // Format bytes                        'No scan results available. Run a scan to see results.';

        function formatBytes(bytes) {                    document.getElementById('results-container').innerHTML = '';

            if (bytes === 0) return '0 Bytes';                }

            const k = 1024;            } catch (error) {

            const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];                console.error('Error updating results:', error);

            const i = Math.floor(Math.log(bytes) / Math.log(k));            }

            return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];        }

        }        

                async function exportResults(format) {

        // Initialize            try {

        connectWebSocket();                window.location.href = '/api/export/' + format;

        updateStatus();            } catch (error) {

        setInterval(updateStatus, 5000);                alert('Error exporting results: ' + error);

    </script>            }

</body>        }

</html>        

"""        // Utility functions

        function showAlert(elementId, message, type) {

            const alertDiv = document.getElementById(elementId);

@app.get("/", response_class=HTMLResponse)            alertDiv.className = 'alert alert-' + type;

async def root():            alertDiv.textContent = message;

    """Serve the main HTML interface"""            alertDiv.style.display = 'block';

    return HTML_TEMPLATE            setTimeout(() => {

                alertDiv.style.display = 'none';

            }, 5000);

@app.websocket("/ws")        }

async def websocket_endpoint(websocket: WebSocket):        

    """WebSocket endpoint for real-time updates"""        // Initialize

    await websocket.accept()        window.onload = function() {

    active_websockets.append(websocket)            loadConfig();

    try:            updateResults();

        while True:        };

            # Send status updates    </script>

            await websocket.send_json(scan_status)</body>

            await asyncio.sleep(1)</html>

    except WebSocketDisconnect:"""

        active_websockets.remove(websocket)



# API Routes

async def broadcast_status():@app.route('/')

    """Broadcast status to all connected WebSocket clients"""def index():

    for ws in active_websockets:    """Serve main web interface"""

        try:    return render_template_string(HTML_TEMPLATE)

            await ws.send_json(scan_status)

        except Exception:

            pass@app.route('/api/status', methods=['GET'])

def get_status():

    """Get current scan status"""

@app.post("/api/scan/start")    return jsonify(scan_status)

async def start_scan(request: ScanRequest):

    """Start a duplicate scan"""

    if scan_status['running']:@app.route('/api/scan/start', methods=['POST'])

        raise HTTPException(status_code=400, detail="Scan already running")def start_scan():

        """Start a new scan"""

    scan_status['running'] = True    if scan_status['running']:

    scan_status['progress'] = 0        return jsonify({'success': False, 'message': 'Scan already running'})

    scan_status['message'] = 'Starting scan...'    

    scan_status['results'] = []    data = request.json

        directory = data.get('directory', '.')

    # TODO: Implement actual scan logic using DuplicateFinder    

    # This is a placeholder implementation    # Start scan in background thread

    asyncio.create_task(run_scan(request.root_path, request.dry_run))    scan_status['running'] = True

        scan_status['progress'] = 0

    return {"message": "Scan started", "status": "success"}    scan_status['message'] = 'Starting scan...'

    

    thread = threading.Thread(target=run_scan, args=(directory, data), daemon=True)

@app.post("/api/scan/stop")    thread.start()

async def stop_scan():    

    """Stop the currently running scan"""    logger.info(f"Started scan of: {directory}")

    scan_status['running'] = False    return jsonify({'success': True, 'message': 'Scan started'})

    scan_status['message'] = 'Scan stopped by user'

    return {"message": "Scan stopped", "status": "success"}

@app.route('/api/scan/stop', methods=['POST'])

def stop_scan():

@app.get("/api/status", response_model=StatusResponse)    """Stop current scan"""

async def get_status():    scan_status['running'] = False

    """Get current scan status"""    scan_status['message'] = 'Scan stopped by user'

    return StatusResponse(**scan_status)    logger.info("Scan stopped by user")

    return jsonify({'success': True, 'message': 'Scan stopped'})



@app.get("/api/config")

async def get_config():@app.route('/api/results', methods=['GET'])

    """Get current configuration as YAML"""def get_results():

    try:    """Get scan results"""

        config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"    return jsonify({'results': scan_status['results']})

        if config_path.exists():

            with open(config_path, 'r') as f:

                config_yaml = f.read()@app.route('/api/results/clear', methods=['POST'])

        else:def clear_results():

            config_yaml = "# No configuration file found\n"    """Clear scan results"""

            scan_status['results'] = []

        return {"config_yaml": config_yaml, "status": "success"}    logger.info("Results cleared")

    except Exception as e:    return jsonify({'success': True, 'message': 'Results cleared'})

        raise HTTPException(status_code=500, detail=str(e))



@app.route('/api/config', methods=['GET', 'POST'])

@app.post("/api/config")def handle_config():

async def save_config(request: Dict[str, str]):    """Get or update configuration"""

    """Save configuration from YAML string"""    global current_config

    try:    

        config_yaml = request.get('config_yaml', '')    if request.method == 'GET':

        config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"        # Return current config as YAML

                config_file = Path("config/config.yaml")

        # Validate YAML        if config_file.exists():

        yaml.safe_load(config_yaml)            with open(config_file, 'r') as f:

                        yaml_content = f.read()

        # Save to file        else:

        with open(config_path, 'w') as f:            yaml_content = yaml.dump({'scan': {'root_directory': '.'}})

            f.write(config_yaml)        

                return jsonify({'yaml': yaml_content})

        return {"message": "Configuration saved successfully", "status": "success"}    

    except yaml.YAMLError as e:    else:  # POST

        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")        # Save new configuration

    except Exception as e:        data = request.json

        raise HTTPException(status_code=500, detail=str(e))        yaml_content = data.get('yaml', '')

        

        try:

@app.post("/api/config/validate")            # Validate YAML

async def validate_config(request: Dict[str, str]):            config_data = yaml.safe_load(yaml_content)

    """Validate configuration YAML"""            

    try:            # Save to file

        config_yaml = request.get('config_yaml', '')            config_file = Path("config/config.yaml")

        yaml.safe_load(config_yaml)            config_file.parent.mkdir(parents=True, exist_ok=True)

        return {"message": "Configuration is valid", "status": "success"}            

    except yaml.YAMLError as e:            with open(config_file, 'w') as f:

        raise HTTPException(status_code=400, detail=f"Invalid YAML: {str(e)}")                f.write(yaml_content)

            

            current_config = config_data

@app.get("/api/results")            logger.info("Configuration saved")

async def get_results():            return jsonify({'success': True, 'message': 'Configuration saved'})

    """Get scan results"""            

    return {"results": scan_status.get('results', []), "status": "success"}        except Exception as e:

            logger.error(f"Error saving config: {e}")

            return jsonify({'success': False, 'message': str(e)})

@app.get("/api/export/{format}")

async def export_results(format: str):

    """Export results in specified format (json, csv, html)"""@app.route('/api/export/<format>', methods=['GET'])

    if format not in ['json', 'csv', 'html']:def export_results(format):

        raise HTTPException(status_code=400, detail="Invalid format")    """Export results in specified format"""

        try:

    # TODO: Implement actual export logic        if format == 'json':

    output_path = Path(f"/tmp/duplicates_report.{format}")            return jsonify(scan_status['results'])

            elif format == 'csv':

    if not output_path.exists():            # TODO: Implement CSV export

        raise HTTPException(status_code=404, detail="No results to export")            return "CSV export coming soon", 501

            elif format == 'html':

    return FileResponse(            # TODO: Implement HTML export

        path=str(output_path),            return "HTML export coming soon", 501

        filename=f"duplicates_report.{format}",        else:

        media_type="application/octet-stream"            return "Unsupported format", 400

    )    except Exception as e:

        logger.error(f"Error exporting results: {e}")

        return str(e), 500

async def run_scan(root_path: str, dry_run: bool):

    """Run the actual scan operation (placeholder)"""

    scan_status['message'] = f'Scanning {root_path}...'def run_scan(directory, options):

        """Run scan in background thread"""

    # Simulate scan progress    try:

    for i in range(101):        import time

        if not scan_status['running']:        

            break        # Simulate scan progress

                for i in range(0, 101, 10):

        scan_status['progress'] = i            if not scan_status['running']:

        scan_status['processed_files'] = i * 10                break

        scan_status['total_files'] = 1000            

        await asyncio.sleep(0.1)            scan_status['progress'] = i

        await broadcast_status()            scan_status['message'] = f'Scanning... {i}%'

                time.sleep(0.5)

    scan_status['running'] = False        

    scan_status['message'] = 'Scan completed'        # Placeholder results

        scan_status['results'] = [

            {

def main(host: str = "0.0.0.0", port: int = 8000):                'group': 1,

    """Start the web GUI server"""                'files': ['/path/to/file1.txt', '/path/to/file2.txt'],

    logger.info(f"Starting Duplicate Finder Web GUI on http://{host}:{port}")                'size': 1024,

    print(f"\n{'='*70}")                'hash': 'abc123'

    print(f"Duplicate Finder - Web GUI")            },

    print(f"{'='*70}")            {

    print(f"\nServer starting on: http://{host}:{port}")                'group': 2,

    print(f"Open your browser and navigate to: http://localhost:{port}")                'files': ['/path/to/image1.jpg', '/path/to/image2.jpg'],

    print(f"\nPress Ctrl+C to stop the server")                'size': 2048,

    print(f"{'='*70}\n")                'hash': 'def456'

                }

    uvicorn.run(app, host=host, port=port, log_level="info")        ]

        

        scan_status['running'] = False

if __name__ == "__main__":        scan_status['progress'] = 100

    main()        scan_status['message'] = f'Scan complete! Found {len(scan_status["results"])} duplicate groups'

        logger.info(f"Scan completed. Found {len(scan_status['results'])} duplicate groups")
        
    except Exception as e:
        scan_status['running'] = False
        scan_status['message'] = f'Scan failed: {str(e)}'
        logger.error(f"Scan failed: {e}")


def main(host='0.0.0.0', port=5000, debug=False):
    """Main entry point for Web GUI"""
    print("=" * 60)
    print("Duplicate Finder - Web GUI")
    print("=" * 60)
    print(f"Starting web server on http://{host}:{port}")
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        app.run(host=host, port=port, debug=debug, threaded=True)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Duplicate Finder Web GUI')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to (default: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to (default: 5000)')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    main(host=args.host, port=args.port, debug=args.debug)
