#!/usr/bin/env python3
"""
Cross-Platform Deployment Script
Universal Project Enhancement Framework v9.0.0 Compliant

This Python-first deployment script replaces platform-specific deployment scripts
and provides unified deployment capabilities across different environments.

Features:
- WSL deployment with Intel corporate configuration
- Docker container deployment
- Enterprise mass deployment
- Local development setup
- Cross-platform compatibility
"""

import sys
import os
import platform
import subprocess
import shutil
import json
import tempfile
from pathlib import Path
import zipfile


class DuplicateFinderDeployer:
    """Cross-platform deployer for Duplicate File Finder."""
    
    def __init__(self):
        self.platform = self._detect_platform()
        self.project_root = Path(__file__).parent.parent
        self.python_cmd = sys.executable
        
    def _detect_platform(self):
        """Detect the current platform and environment."""
        system = platform.system().lower()
        
        if system == "windows":
            return "windows"
        elif system == "linux":
            # Check if running in WSL
            try:
                with open("/proc/version", "r") as f:
                    if "microsoft" in f.read().lower():
                        return "wsl"
            except:
                pass
            return "linux"
        elif system == "darwin":
            return "macos"
        else:
            return "unknown"
    
    def deploy_wsl_intel(self, verbose=False):
        """Deploy to WSL with Intel corporate configuration."""
        print("🐧 Deploying to WSL with Intel Configuration")
        print("=" * 50)
        
        if self.platform != "windows":
            print("❌ WSL deployment is only available on Windows")
            return False
        
        try:
            # Check WSL availability
            if not self._check_wsl_availability():
                print("❌ WSL is not available or not properly configured")
                return False
            
            # Set up project directory in WSL
            wsl_project_dir = "~/duplicate-finder"
            
            print(f"📁 Setting up project directory: {wsl_project_dir}")
            
            # Create directory in WSL
            subprocess.run(["wsl", "mkdir", "-p", wsl_project_dir], check=True)
            
            # Copy project files to WSL
            print("📋 Copying project files to WSL")
            self._copy_to_wsl(wsl_project_dir)
            
            # Install dependencies in WSL
            print("📦 Installing dependencies in WSL")
            install_commands = [
                f"cd {wsl_project_dir}",
                "python3 -m pip install --user -r requirements.txt",
                "python3 scripts/install.py --mode user --intel-config"
            ]
            
            wsl_command = " && ".join(install_commands)
            result = subprocess.run(
                ["wsl", "bash", "-c", wsl_command], 
                capture_output=True, text=True
            )
            
            if result.returncode != 0:
                print("❌ WSL installation failed")
                if verbose:
                    print("Error output:")
                    print(result.stderr)
                return False
            
            # Test installation
            print("🧪 Testing WSL installation")
            test_result = subprocess.run([
                "wsl", "bash", "-c", 
                f"cd {wsl_project_dir} && python3 main_entry_point.py validate"
            ], capture_output=True, text=True)
            
            if test_result.returncode == 0:
                print("✅ WSL deployment successful!")
                print()
                print("Usage:")
                print(f"  wsl bash -c 'cd {wsl_project_dir} && python3 main_entry_point.py --help'")
                print(f"  wsl bash -c 'cd {wsl_project_dir} && python3 main_entry_point.py scan --help'")
                print()
                print("Quick access commands:")
                print(f"  wsl bash -c 'cd {wsl_project_dir} && bash'")
                return True
            else:
                print("❌ WSL installation validation failed")
                if verbose:
                    print("Error output:")
                    print(test_result.stderr)
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"❌ WSL deployment command failed: {e}")
            return False
        except Exception as e:
            print(f"❌ WSL deployment error: {e}")
            if verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def deploy_docker(self, image_name="duplicate-finder", verbose=False):
        """Deploy using Docker containers."""
        print(f"🐳 Deploying Docker container: {image_name}")
        print("=" * 50)
        
        try:
            # Check Docker availability
            if not self._check_docker_availability():
                print("❌ Docker is not available or not properly configured")
                return False
            
            # Create Dockerfile if it doesn't exist
            dockerfile_path = self.project_root / "Dockerfile"
            if not dockerfile_path.exists():
                self._create_dockerfile(dockerfile_path)
            
            # Build Docker image
            print(f"🔨 Building Docker image: {image_name}")
            build_result = subprocess.run([
                "docker", "build", "-t", f"{image_name}:latest", str(self.project_root)
            ], capture_output=not verbose)
            
            if build_result.returncode != 0:
                print("❌ Docker build failed")
                return False
            
            # Test Docker image
            print("🧪 Testing Docker image")
            test_result = subprocess.run([
                "docker", "run", "--rm", f"{image_name}:latest", "validate"
            ], capture_output=True, text=True)
            
            if test_result.returncode == 0:
                print("✅ Docker deployment successful!")
                print()
                print("Usage:")
                print(f"  docker run --rm -v /path/to/scan:/data {image_name}:latest scan --root /data")
                print(f"  docker run --rm {image_name}:latest --help")
                return True
            else:
                print("❌ Docker image validation failed")
                if verbose:
                    print("Error output:")
                    print(test_result.stderr)
                return False
                
        except Exception as e:
            print(f"❌ Docker deployment error: {e}")
            if verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def deploy_enterprise(self, target_dir=None, verbose=False):
        """Create enterprise deployment package."""
        print("🏢 Creating Enterprise Deployment Package")
        print("=" * 50)
        
        if target_dir is None:
            target_dir = self.project_root / "enterprise_deployment"
        else:
            target_dir = Path(target_dir)
        
        try:
            # Clean and create target directory
            if target_dir.exists():
                shutil.rmtree(target_dir)
            target_dir.mkdir(parents=True)
            
            print(f"📁 Creating package in: {target_dir}")
            
            # Copy essential files
            essential_files = [
                "main_entry_point.py",
                "requirements.txt", 
                "README.md",
                "LICENSE"
            ]
            
            for file_name in essential_files:
                src_file = self.project_root / file_name
                if src_file.exists():
                    shutil.copy2(src_file, target_dir / file_name)
                    print(f"  ✅ {file_name}")
            
            # Copy essential directories
            essential_dirs = ["src", "config", "docs", "scripts"]
            for dir_name in essential_dirs:
                src_dir = self.project_root / dir_name
                if src_dir.exists():
                    dst_dir = target_dir / dir_name
                    if dst_dir.exists():
                        shutil.rmtree(dst_dir)
                    shutil.copytree(src_dir, dst_dir)
                    print(f"  ✅ {dir_name}/")
            
            # Create enterprise installer
            installer_script = target_dir / "enterprise_install.py"
            self._create_enterprise_installer(installer_script)
            
            # Create deployment documentation
            self._create_enterprise_docs(target_dir)
            
            # Create ZIP package
            package_name = f"duplicate-finder-enterprise-{platform.system().lower()}.zip"
            package_path = self.project_root / package_name
            
            print(f"📦 Creating ZIP package: {package_name}")
            with zipfile.ZipFile(package_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in target_dir.rglob("*"):
                    if file_path.is_file():
                        arcname = file_path.relative_to(target_dir)
                        zipf.write(file_path, arcname)
            
            print("✅ Enterprise deployment package created!")
            print()
            print("Deployment Instructions:")
            print(f"1. Extract {package_name} on target systems")
            print("2. Run: python enterprise_install.py")
            print("3. Follow the installation prompts")
            print()
            print(f"Package location: {package_path}")
            print(f"Extracted files: {target_dir}")
            
            return True
            
        except Exception as e:
            print(f"❌ Enterprise deployment error: {e}")
            if verbose:
                import traceback
                traceback.print_exc()
            return False
    
    def _check_wsl_availability(self):
        """Check if WSL is available."""
        try:
            result = subprocess.run(["wsl", "--status"], capture_output=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def _check_docker_availability(self):
        """Check if Docker is available."""
        try:
            result = subprocess.run(["docker", "--version"], capture_output=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def _copy_to_wsl(self, wsl_project_dir):
        """Copy project files to WSL."""
        # Convert Windows path to WSL path
        windows_project_path = str(self.project_root).replace("\\", "/").replace("C:", "/mnt/c")
        
        # Handle special characters in paths
        import shlex
        
        # First, create the directory structure
        create_dir_cmd = ["wsl", "mkdir", "-p", wsl_project_dir]
        subprocess.run(create_dir_cmd, check=True)
        
        # Use a simpler copy approach that handles spaces in paths
        copy_cmd = [
            "wsl", "bash", "-c", 
            f"cd '{wsl_project_dir}' && "
            f"cp -r {shlex.quote(windows_project_path)}/* . 2>/dev/null || "
            f"echo 'Fallback copy method' && "
            f"find {shlex.quote(windows_project_path)} -maxdepth 1 -type f -exec cp {{}} . \\; && "
            f"find {shlex.quote(windows_project_path)} -maxdepth 1 -type d ! -name '.*' ! -name '__pycache__' -exec cp -r {{}} . \\;"
        ]
        
        subprocess.run(copy_cmd, check=True)
    
    def _create_dockerfile(self, dockerfile_path):
        """Create a Dockerfile for containerized deployment."""
        dockerfile_content = '''# Duplicate File Finder Docker Image
# Universal Project Enhancement Framework v9.0.0 Compliant
FROM python:3.9-slim

# Set metadata
LABEL maintainer="Duplicate Finder Team"
LABEL version="3.0.0"
LABEL description="Production-ready duplicate file detection system"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create non-root user for security
RUN useradd -m -s /bin/bash appuser && \\
    chown -R appuser:appuser /app
USER appuser

# Create volume mount point for data
VOLUME ["/data"]

# Set entry point
ENTRYPOINT ["python", "main_entry_point.py"]
CMD ["--help"]

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
    CMD python main_entry_point.py validate || exit 1
'''
        
        with open(dockerfile_path, "w", encoding="utf-8") as f:
            f.write(dockerfile_content)
        
        print(f"✅ Created Dockerfile: {dockerfile_path}")
    
    def _create_enterprise_installer(self, installer_path):
        """Create enterprise installation script."""
        installer_content = '''#!/usr/bin/env python3
"""
Enterprise Installation Script
Simplified installer for enterprise environments.
"""

import sys
import os
import subprocess
import platform

def main():
    print("🏢 Enterprise Duplicate File Finder Installation")
    print("=" * 55)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print(f"❌ Python 3.8+ required (found {platform.python_version()})")
        return 1
    
    print(f"✅ Python {platform.python_version()} detected")
    
    try:
        # Install dependencies
        print("📦 Installing dependencies...")
        subprocess.run([
            sys.executable, "-m", "pip", "install", "--user", "-r", "requirements.txt"
        ], check=True)
        print("✅ Dependencies installed")
        
        # Validate installation
        print("🔍 Validating installation...")
        result = subprocess.run([
            sys.executable, "main_entry_point.py", "validate"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Installation validated successfully")
        else:
            print("⚠️  Installation validation had warnings:")
            print(result.stdout)
        
        print()
        print("🎉 Enterprise installation complete!")
        print()
        print("Quick Start:")
        print("  python main_entry_point.py --help")
        print("  python main_entry_point.py scan --help")
        print("  python main_entry_point.py scan --root /path/to/scan --dry-run")
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
'''
        
        with open(installer_path, "w", encoding="utf-8") as f:
            f.write(installer_content)
        
        print(f"✅ Created enterprise installer: {installer_path}")
    
    def _create_enterprise_docs(self, target_dir):
        """Create enterprise deployment documentation."""
        deployment_guide = target_dir / "ENTERPRISE_DEPLOYMENT.md"
        
        guide_content = '''# Enterprise Deployment Guide

## Quick Start

1. **Extract the deployment package**
   ```bash
   unzip duplicate-finder-enterprise-*.zip
   cd duplicate-finder-enterprise/
   ```

2. **Run the enterprise installer**
   ```bash
   python enterprise_install.py
   ```

3. **Verify installation**
   ```bash
   python main_entry_point.py validate
   ```

## Usage Examples

### Basic Scan
```bash
python main_entry_point.py scan --root /path/to/scan --dry-run
```

### Enterprise Scan with Corporate Proxy
```bash
python main_entry_point.py scan --config config/config_intel.yaml --root /corporate/data
```

### Batch Processing
```bash
python main_entry_point.py scan --root /data --output results.json --quiet
```

## Configuration

The system uses YAML configuration files located in the `config/` directory:

- `config.yaml` - Default configuration
- `config_intel.yaml` - Intel corporate configuration with proxy settings

## System Requirements

- Python 3.8 or higher
- 100MB free disk space
- Network access for dependency installation

## Support

For enterprise support, contact your IT administrator or refer to the documentation in the `docs/` directory.
'''
        
        with open(deployment_guide, "w", encoding="utf-8") as f:
            f.write(guide_content)
        
        print(f"✅ Created deployment guide: {deployment_guide}")


def main():
    """Main deployment entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Duplicate File Finder Deployment Tool")
    parser.add_argument(
        "target",
        choices=["wsl-intel", "docker", "enterprise"],
        help="Deployment target"
    )
    parser.add_argument(
        "--image-name",
        default="duplicate-finder",
        help="Docker image name (for docker target)"
    )
    parser.add_argument(
        "--target-dir",
        help="Target directory (for enterprise target)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    deployer = DuplicateFinderDeployer()
    
    if args.target == "wsl-intel":
        success = deployer.deploy_wsl_intel(args.verbose)
    elif args.target == "docker":
        success = deployer.deploy_docker(args.image_name, args.verbose)
    elif args.target == "enterprise":
        success = deployer.deploy_enterprise(args.target_dir, args.verbose)
    else:
        print(f"❌ Unknown target: {args.target}")
        return 1
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())