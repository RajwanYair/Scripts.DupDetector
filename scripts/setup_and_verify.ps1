#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Cross-platform setup and verification for Duplicate Detector

.DESCRIPTION
    Sets up the project on Windows and WSL, installs dependencies,
    and verifies all Sprint 1 features are working correctly.

.PARAMETER WSL
    Also setup and test in WSL

.PARAMETER SkipInstall
    Skip dependency installation

.EXAMPLE
    .\setup_and_verify.ps1
    .\setup_and_verify.ps1 -WSL
#>

param(
    [switch]$WSL,
    [switch]$SkipInstall
)

$ErrorActionPreference = "Continue"
$ProjectRoot = $PSScriptRoot

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Duplicate Detector - Setup & Verify" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Function to find Python
function Find-Python {
    # Try common commands first
    $pythonCommands = @('python3', 'python', 'py')
    
    foreach ($cmd in $pythonCommands) {
        try {
            $version = & $cmd --version 2>&1
            if ($LASTEXITCODE -eq 0 -and $version -match "Python") {
                Write-Host "✓ Found Python: $cmd ($version)" -ForegroundColor Green
                return $cmd
            }
        } catch {
            continue
        }
    }
    
    # Search for Python installations in common locations
    Write-Host "  Searching for Python installations..." -ForegroundColor Gray
    $pythonExes = Get-Command python*.exe -ErrorAction SilentlyContinue | 
    Where-Object { $_.Source -notmatch "WindowsApps" } |
    Select-Object -First 1
    
    if ($pythonExes) {
        $version = & $pythonExes.Source --version 2>&1
        Write-Host "✓ Found Python: $($pythonExes.Source) ($version)" -ForegroundColor Green
        return $pythonExes.Source
    }
    
    Write-Host "✗ Python not found. Please install Python 3.8+" -ForegroundColor Red
    Write-Host "  Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    return $null
}

# Function to test module import
function Test-PythonModule {
    param($PythonCmd, $Module)
    
    $result = & $PythonCmd -c "import $Module; print('OK')" 2>&1
    return ($result -eq "OK")
}

# Windows Setup
Write-Host "`n--- Windows Setup ---`n" -ForegroundColor Yellow

$python = Find-Python
if (-not $python) {
    Write-Host "`n⚠ Cannot proceed without Python. Please install Python and run again." -ForegroundColor Red
    exit 1
}

if (-not $SkipInstall) {
    Write-Host "`nInstalling dependencies..." -ForegroundColor Cyan
    
    # Install core dependencies
    Write-Host "  Installing core packages..." -ForegroundColor Gray
    & $python -m pip install --upgrade pip setuptools wheel --quiet
    & $python -m pip install -r "$ProjectRoot\requirements.txt" --quiet
    
    # Install high-performance hashers
    Write-Host "  Installing high-performance hashers..." -ForegroundColor Gray
    & $python -m pip install xxhash blake3 --quiet
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
    } else {
        Write-Host "⚠ Some dependencies may have failed to install" -ForegroundColor Yellow
    }
}

# Verify imports
Write-Host "`nVerifying Python modules..." -ForegroundColor Cyan

$modules = @{
    'yaml'   = 'PyYAML'
    'psutil' = 'psutil'
    'xxhash' = 'xxhash (high-performance)'
    'blake3' = 'blake3 (high-performance)'
    'tqdm'   = 'tqdm'
    'rich'   = 'rich'
}

$allGood = $true
foreach ($module in $modules.Keys) {
    if (Test-PythonModule $python $module) {
        Write-Host "  ✓ $($modules[$module])" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($modules[$module])" -ForegroundColor Red
        $allGood = $false
    }
}

# Run verification script
if ($allGood) {
    Write-Host "`nRunning Sprint 1 verification..." -ForegroundColor Cyan
    
    if (Test-Path "$ProjectRoot\verify_sprint1.py") {
        & $python "$ProjectRoot\verify_sprint1.py"
    } else {
        Write-Host "  ⚠ verify_sprint1.py not found" -ForegroundColor Yellow
    }
} else {
    Write-Host "`n⚠ Some modules missing. Install with:" -ForegroundColor Yellow
    Write-Host "  $python -m pip install -r requirements.txt xxhash blake3" -ForegroundColor Gray
}

# WSL Setup
if ($WSL) {
    Write-Host "`n`n--- WSL Setup ---`n" -ForegroundColor Yellow
    
    # Check if WSL is available
    try {
        $wslVersion = wsl --version 2>&1
        Write-Host "✓ WSL is available" -ForegroundColor Green
    } catch {
        Write-Host "✗ WSL not available. Install with: wsl --install" -ForegroundColor Red
        exit 0
    }
    
    # Get WSL path
    $wslPath = (wsl pwd).Trim()
    Write-Host "WSL working directory: $wslPath" -ForegroundColor Gray
    
    # Check Python in WSL
    Write-Host "`nChecking Python in WSL..." -ForegroundColor Cyan
    $wslPython = wsl which python3 2>&1
    if ($LASTEXITCODE -eq 0) {
        $wslPythonVersion = wsl python3 --version 2>&1
        Write-Host "✓ Python in WSL: $wslPythonVersion" -ForegroundColor Green
        
        if (-not $SkipInstall) {
            Write-Host "`nInstalling dependencies in WSL..." -ForegroundColor Cyan
            
            # Update pip
            wsl python3 -m pip install --upgrade pip setuptools wheel --quiet --user
            
            # Install dependencies
            wsl python3 -m pip install PyYAML psutil requests tqdm rich xxhash blake3 --quiet --user
            
            Write-Host "✓ WSL dependencies installed" -ForegroundColor Green
        }
        
        # Test imports in WSL
        Write-Host "`nVerifying Python modules in WSL..." -ForegroundColor Cyan
        
        $wslModules = @('yaml', 'psutil', 'xxhash', 'blake3', 'tqdm', 'rich')
        $wslAllGood = $true
        
        foreach ($module in $wslModules) {
            $test = wsl python3 -c "import $module; print('OK')" 2>&1
            if ($test -eq "OK") {
                Write-Host "  ✓ $module" -ForegroundColor Green
            } else {
                Write-Host "  ✗ $module" -ForegroundColor Red
                $wslAllGood = $false
            }
        }
        
        if ($wslAllGood) {
            Write-Host "`n✓ WSL setup complete" -ForegroundColor Green
        }
        
    } else {
        Write-Host "✗ Python3 not found in WSL" -ForegroundColor Red
        Write-Host "  Install with: wsl sudo apt update && wsl sudo apt install python3 python3-pip" -ForegroundColor Yellow
    }
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Setup Summary" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

if ($allGood) {
    Write-Host "✓ Windows: Ready to use" -ForegroundColor Green
    Write-Host "`nQuick commands:" -ForegroundColor Cyan
    Write-Host "  $python verify_sprint1.py          # Verify features" -ForegroundColor Gray
    Write-Host "  $python tests\benchmark_performance.py  # Run benchmarks" -ForegroundColor Gray
    Write-Host "  $python src\high_performance_hash.py <file>  # Hash a file" -ForegroundColor Gray
} else {
    Write-Host "⚠ Windows: Some issues detected" -ForegroundColor Yellow
}

if ($WSL -and $wslAllGood) {
    Write-Host "✓ WSL: Ready to use" -ForegroundColor Green
}

Write-Host "`n========================================`n" -ForegroundColor Cyan
