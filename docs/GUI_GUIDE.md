# GUI Usage Guide

**Duplicate Detector - GUI Interfaces**  
**Universal Project Enhancement Framework v11.0.0**

This guide covers both the Desktop GUI (Tkinter) and Web GUI (FastAPI) interfaces for the Duplicate Detector application.

---

## Table of Contents

1. [Overview](#overview)
2. [Desktop GUI (Tkinter)](#desktop-gui-tkinter)
3. [Web GUI (FastAPI)](#web-gui-fastapi)
4. [Configuration Management](#configuration-management)
5. [Common Features](#common-features)
6. [Troubleshooting](#troubleshooting)

---

## Overview

The Duplicate Detector provides two GUI interfaces with complete feature parity:

- **Desktop GUI**: Native application using Python's built-in Tkinter library
- **Web GUI**: Browser-based interface using FastAPI framework

Both interfaces provide access to all functionality available in the CLI, including:
- File scanning and duplicate detection
- Configuration management
- Results visualization
- Export options
- Log viewing
- System validation

---

## Desktop GUI (Tkinter)

### Launching the Desktop GUI

```bash
# Basic launch
python dup-detector.py gui

# With specific configuration
python dup-detector.py gui --config config/production.yaml
```

### System Requirements

- Python 3.8+
- Tkinter (usually pre-installed with Python)
- Install via apt: `sudo apt install python3-tk`

### Desktop GUI Features

#### Main Window

The main window provides access to all functionality:

1. **Scan Tab**
   - Select directories to scan
   - Configure scan options
   - Start/stop scanning
   - View real-time progress

2. **Results Tab**
   - View duplicate groups
   - Sort and filter results
   - Select actions (delete, move, ignore)
   - Export results

3. **Configuration Tab**
   - Edit all configuration options
   - Load/save configuration files
   - Validate configuration
   - Reset to defaults

4. **Logs Tab**
   - View application logs
   - Filter by log level
   - Export logs
   - Clear logs

5. **Help Tab**
   - Documentation access
   - About information
   - Keyboard shortcuts
   - Tips and tricks

#### Keyboard Shortcuts

- `Ctrl+O`: Open configuration file
- `Ctrl+S`: Save configuration
- `Ctrl+N`: New scan
- `Ctrl+Q`: Quit application
- `F1`: Help
- `F5`: Refresh results
- `Ctrl+E`: Export results

#### Configuration Editor

The configuration editor provides a user-friendly interface to modify all YAML settings:

1. **Structured View**: Settings organized by category
2. **Validation**: Real-time validation of input values
3. **Help Text**: Tooltips explaining each setting
4. **Templates**: Load from template configurations
5. **Export**: Save custom configurations

---

## Web GUI (FastAPI)

### Launching the Web GUI

```bash
# Basic launch (default: http://127.0.0.1:8000)
python dup-detector.py gui --web

# Custom host and port
python dup-detector.py gui --web --host 0.0.0.0 --port 8080

# With specific configuration
python dup-detector.py gui --web --config config/production.yaml
```

### System Requirements

- Python 3.8+
- FastAPI and Uvicorn
- Install via pip: `pip install fastapi uvicorn[standard]`

### Web GUI Features

#### Dashboard

Access the dashboard at `http://localhost:8000/`

1. **Overview Panel**
   - System status
   - Recent scans
   - Quick statistics
   - Active operations

2. **Scan Interface**
   - Directory selection
   - Scan configuration
   - Real-time progress updates
   - WebSocket-based live updates

3. **Results Viewer**
   - Interactive duplicate groups
   - Sortable columns
   - Bulk actions
   - Export options

4. **Configuration Manager**
   - Web-based YAML editor
   - Syntax highlighting
   - Validation on save
   - Configuration history

5. **API Documentation**
   - Interactive API docs at `/docs`
   - OpenAPI specification at `/openapi.json`
   - Try API endpoints directly

#### REST API Endpoints

The Web GUI exposes a RESTful API for programmatic access:

```
GET  /api/status          - Get application status
POST /api/scan            - Start a new scan
GET  /api/scan/{id}       - Get scan results
POST /api/config          - Update configuration
GET  /api/config          - Get current configuration
GET  /api/results/{id}    - Get specific results
POST /api/results/export  - Export results
```

#### WebSocket Updates

Real-time progress updates via WebSocket:

```javascript
// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/ws');

// Receive progress updates
ws.onmessage = (event) => {
    const progress = JSON.parse(event.data);
    console.log(`Progress: ${progress.percentage}%`);
};
```

---

## Configuration Management

Both GUI interfaces provide complete configuration management capabilities.

### Loading Configuration

1. **Desktop GUI**: File → Open Configuration → Select YAML file
2. **Web GUI**: Configuration → Load → Browse files

### Editing Configuration

#### Desktop GUI

- Tree view of all settings
- Double-click to edit values
- Type-appropriate editors (numbers, text, checkboxes)
- Validation before saving

#### Web GUI

- YAML editor with syntax highlighting
- Real-time validation
- Auto-completion
- Template insertion

### Configuration Options

Key configuration categories:

```yaml
scanning:
  root_dirs: []              # Directories to scan
  min_size: 0                # Minimum file size (bytes)
  hash_algorithm: sha256     # Hash algorithm
  perceptual_hashing: false  # Enable image similarity

performance:
  threads: 4                 # Worker threads
  memory_limit_mb: 1024      # Memory limit
  timeout_seconds: 300       # Operation timeout

logging:
  level: INFO                # Log level
  file_logging: true         # Enable file logging
  log_dir: logs              # Log directory

gui:
  theme: default             # GUI theme
  window_size: [1024, 768]   # Window dimensions
  font_size: 12              # Font size

output:
  formats: [json, csv, html] # Output formats
  output_dir: output         # Output directory
```

### Saving Configuration

1. **Desktop GUI**: File → Save Configuration → Choose location
2. **Web GUI**: Configuration → Save → Confirm

### Validating Configuration

Both GUIs validate configuration before saving:

- Required fields present
- Correct data types
- Valid value ranges
- Path existence checks

---

## Common Features

### Scan Operations

#### Starting a Scan

**Desktop GUI:**
1. Navigate to Scan tab
2. Click "Add Directory" to select folders
3. Configure scan options
4. Click "Start Scan"

**Web GUI:**
1. Go to Scan page
2. Enter directory paths or browse
3. Set scan options
4. Click "Start Scan"

#### Progress Tracking

Both GUIs provide real-time progress:

- Files processed / Total files
- Current file being processed
- Elapsed time
- Estimated time remaining
- Duplicates found count
- Memory usage

#### Stopping a Scan

- Click "Stop" button at any time
- Partial results are saved
- Can resume later

### Results Management

#### Viewing Results

**Desktop GUI:**
- Results tab shows duplicate groups
- Expand groups to see individual files
- Double-click files to open location

**Web GUI:**
- Results page displays grouped duplicates
- Click groups to expand
- Interactive file previews

#### Acting on Duplicates

Available actions:

1. **Delete**: Remove duplicate files (to trash if possible)
2. **Move**: Move files to another location
3. **Ignore**: Mark as reviewed, exclude from future scans
4. **Keep**: Mark preferred file to keep

#### Exporting Results

**Supported formats:**
- JSON: Machine-readable format
- CSV: Spreadsheet compatible
- HTML: Web-viewable report with styling
- YAML: Human-readable, editable format

**Export steps:**
1. Select results to export (or all)
2. Choose format
3. Specify output location
4. Click "Export"

### Log Viewing

#### Desktop GUI

- Logs tab shows all application logs
- Filter by level (DEBUG, INFO, WARNING, ERROR)
- Search logs by keyword
- Export to file

#### Web GUI

- Logs page with real-time updates
- Level-based filtering
- Date/time range selection
- Download logs button

---

## Troubleshooting

### Desktop GUI Issues

**Issue: GUI won't start**
```bash
# Install Tkinter
sudo apt install python3-tk

# On Windows, reinstall Python with Tkinter option
```

**Issue: GUI appears blank or frozen**
- Check console for error messages
- Update Tkinter: `sudo apt upgrade python3-tk`
- Try running with `--verbose` flag

**Issue: Configuration changes not saving**
- Check file permissions
- Verify YAML syntax
- Look in logs tab for errors

### Web GUI Issues

**Issue: Web GUI won't start**
```bash
# Install required packages
pip install fastapi uvicorn[standard]
```

**Issue: Port already in use**
```bash
# Use different port
python dup-detector.py gui --web --port 8001
```

**Issue: Cannot access from other machines**
```bash
# Bind to all interfaces
python dup-detector.py gui --web --host 0.0.0.0
```

**Issue: Real-time updates not working**
- Check WebSocket connection in browser console
- Verify firewall settings
- Try different browser

### Common Issues

**Issue: Scan is very slow**
- Reduce thread count in configuration
- Disable perceptual hashing if not needed
- Increase memory limit
- Exclude large directories

**Issue: Results not showing duplicates**
- Check minimum file size setting
- Verify hash algorithm selection
- Review scan log for errors
- Ensure sufficient permissions

**Issue: Configuration validation fails**
- Check YAML syntax (indentation, quotes)
- Verify all required fields present
- Ensure value types are correct
- Review validation error messages

---

## Tips and Best Practices

### Performance Optimization

1. **Threading**: Adjust thread count based on CPU cores
2. **Memory**: Set appropriate memory limits
3. **Exclusions**: Exclude system directories
4. **Incremental**: Scan specific directories rather than entire drives

### Configuration Management

1. **Templates**: Create configuration templates for different scenarios
2. **Version Control**: Keep configurations in git
3. **Documentation**: Comment complex settings
4. **Backup**: Regularly backup working configurations

### Result Analysis

1. **Review**: Always review results before deleting
2. **Backup**: Enable backup option for safety
3. **Test**: Use dry-run mode first
4. **Export**: Save results for future reference

---

## Additional Resources

- **Main Documentation**: `docs/README.md`
- **Configuration Guide**: `docs/CONFIGURATION.md`
- **API Documentation**: `docs/API.md`
- **CLI Guide**: `python dup-detector.py --help`
- **Project Spec**: `docs/PROJECT_SPEC_PROMPT.md`

---

## Support

For issues, questions, or contributions:
- Check documentation in `docs/` directory
- Review logs for error messages
- Run validation: `python dup-detector.py validate --check-all`
- Check project repository for updates

---

**Last Updated**: October 20, 2025  
**Version**: 3.1.0  
**Framework**: Universal Project Enhancement Framework v11.0.0
