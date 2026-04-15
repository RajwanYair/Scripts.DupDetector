"""
Deploy Command Handler
Universal Project Enhancement Framework v9.0.0 Compliant

Handles the 'deploy' command for deployment to various environments.
"""

import logging
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def handle_deploy(args, logger):
    """Handle the deploy command."""
    logger.info(f"Executing deploy command for target: {args.target}")

    if args.target == "local":
        return deploy_local(args, logger)
    elif args.target == "wsl":
        return deploy_wsl(args, logger)
    elif args.target == "docker":
        return deploy_docker(args, logger)
    elif args.target == "enterprise":
        return deploy_enterprise(args, logger)
    else:
        logger.error(f"Unknown deployment target: {args.target}")
        return 1


def deploy_local(args, logger):
    """Deploy for local development/testing."""
    logger.info("Deploying for local use")

    try:
        # Check if virtual environment should be created
        project_root = Path(__file__).parent.parent.parent
        venv_path = project_root / "venv"

        if not venv_path.exists():
            logger.info("Creating Python virtual environment")
            subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)

        # Activate virtual environment and install dependencies
        if platform.system() == "Windows":
            pip_cmd = str(venv_path / "Scripts" / "pip.exe")
            python_cmd = str(venv_path / "Scripts" / "python.exe")
        else:
            pip_cmd = str(venv_path / "bin" / "pip")
            python_cmd = str(venv_path / "bin" / "python")

        # Install requirements
        requirements_file = project_root / "requirements.txt"
        if requirements_file.exists():
            logger.info("Installing Python dependencies")
            subprocess.run(
                [pip_cmd, "install", "-r", str(requirements_file)], check=True
            )

        # Test installation
        logger.info("Testing local installation")
        test_result = subprocess.run(
            [python_cmd, str(project_root / "main_entry_point.py"), "validate"],
            capture_output=True,
            text=True,
        )

        if test_result.returncode == 0:
            print("✅ Local deployment successful!")
            print(f"Virtual environment: {venv_path}")
            print(
                f"Activate with: {venv_path}/Scripts/activate"
                if platform.system() == "Windows"
                else f"source {venv_path}/bin/activate"
            )
            return 0
        else:
            logger.error("Local deployment validation failed")
            logger.error(test_result.stderr)
            return 1

    except subprocess.CalledProcessError as e:
        logger.error(f"Deployment command failed: {e}")
        return 1
    except Exception as e:
        logger.error(f"Error during local deployment: {e}")
        return 1


# Legacy compatibility wrapper
def deploy_command(args):
    """Wrapper for handle_deploy to maintain compatibility."""
    import logging

    logger = logging.getLogger(__name__)
    return handle_deploy(args, logger)


def deploy_wsl(args, logger):
    """Deploy to WSL environment."""
    logger.info("Deploying to WSL")

    if platform.system() != "Windows":
        logger.error("WSL deployment is only available on Windows")
        return 1

    try:
        # Check if WSL is available
        wsl_check = subprocess.run(["wsl", "--status"], capture_output=True, text=True)
        if wsl_check.returncode != 0:
            logger.error("WSL is not available or not properly configured")
            return 1

        project_root = Path(__file__).parent.parent.parent

        # Set up project directory in WSL
        wsl_project_dir = "~/duplicate-finder"

        logger.info(f"Setting up project in WSL at {wsl_project_dir}")

        # Create directory in WSL
        subprocess.run(["wsl", "mkdir", "-p", wsl_project_dir], check=True)

        # Copy project files to WSL (using rsync if available, otherwise cp)
        windows_project_path = (
            str(project_root).replace("\\", "/").replace("C:", "/mnt/c")
        )

        copy_cmd = ["wsl", "cp", "-r", f"{windows_project_path}/.", wsl_project_dir]

        logger.info("Copying project files to WSL")
        subprocess.run(copy_cmd, check=True)

        # Install dependencies in WSL
        logger.info("Installing dependencies in WSL")

        install_commands = [
            [
                "wsl",
                "bash",
                "-c",
                f"cd {wsl_project_dir} && python3 -m pip install --user -r requirements.txt",
            ],
            [
                "wsl",
                "bash",
                "-c",
                f"cd {wsl_project_dir} && python3 main_entry_point.py validate",
            ],
        ]

        for cmd in install_commands:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"WSL command failed: {' '.join(cmd)}")
                logger.error(result.stderr)
                return 1

        # Apply Intel configuration if requested
        if args.intel_config:
            logger.info("Applying Intel corporate configuration")
            intel_config_cmd = [
                "wsl",
                "bash",
                "-c",
                f"cd {wsl_project_dir} && cp config/config_intel.yaml config/config.yaml",
            ]
            subprocess.run(intel_config_cmd, check=True)

        print("✅ WSL deployment successful!")
        print(f"Project location: {wsl_project_dir}")
        print(f"Access with: wsl bash -c 'cd {wsl_project_dir} && bash'")

        return 0

    except subprocess.CalledProcessError as e:
        logger.error(f"WSL deployment command failed: {e}")
        return 1
    except Exception as e:
        logger.error(f"Error during WSL deployment: {e}")
        return 1


def deploy_docker(args, logger):
    """Deploy using Docker."""
    logger.info("Deploying with Docker")

    try:
        # Check if Docker is available
        docker_check = subprocess.run(
            ["docker", "--version"], capture_output=True, text=True
        )
        if docker_check.returncode != 0:
            logger.error("Docker is not available or not properly configured")
            return 1

        project_root = Path(__file__).parent.parent.parent

        # Create Dockerfile if it doesn't exist
        dockerfile_path = project_root / "Dockerfile"
        if not dockerfile_path.exists():
            create_dockerfile(dockerfile_path, logger)

        # Build Docker image
        image_name = "duplicate-finder:latest"
        logger.info(f"Building Docker image: {image_name}")

        build_cmd = ["docker", "build", "-t", image_name, str(project_root)]
        build_result = subprocess.run(build_cmd, capture_output=True, text=True)

        if build_result.returncode != 0:
            logger.error("Docker build failed")
            logger.error(build_result.stderr)
            return 1

        # Test the Docker image
        logger.info("Testing Docker image")
        test_cmd = ["docker", "run", "--rm", image_name, "validate"]
        test_result = subprocess.run(test_cmd, capture_output=True, text=True)

        if test_result.returncode != 0:
            logger.error("Docker image validation failed")
            logger.error(test_result.stderr)
            return 1

        print("✅ Docker deployment successful!")
        print(f"Docker image: {image_name}")
        print(
            f"Run with: docker run --rm -v /path/to/scan:/data {image_name} scan --root /data"
        )

        return 0

    except subprocess.CalledProcessError as e:
        logger.error(f"Docker deployment command failed: {e}")
        return 1
    except Exception as e:
        logger.error(f"Error during Docker deployment: {e}")
        return 1


def deploy_enterprise(args, logger):
    """Deploy for enterprise environment."""
    logger.info("Deploying for enterprise environment")

    try:
        project_root = Path(__file__).parent.parent.parent

        # Create enterprise deployment package
        enterprise_dir = project_root / "enterprise_deployment"
        enterprise_dir.mkdir(exist_ok=True)

        # Copy essential files
        essential_files = [
            "main_entry_point.py",
            "requirements.txt",
            "README.md",
            "LICENSE",
        ]

        for file_name in essential_files:
            src_file = project_root / file_name
            if src_file.exists():
                shutil.copy2(src_file, enterprise_dir / file_name)

        # Copy directories
        essential_dirs = ["src", "config", "docs"]
        for dir_name in essential_dirs:
            src_dir = project_root / dir_name
            if src_dir.exists():
                dst_dir = enterprise_dir / dir_name
                if dst_dir.exists():
                    shutil.rmtree(dst_dir)
                shutil.copytree(src_dir, dst_dir)

        # Create enterprise configuration
        if args.intel_config:
            logger.info("Including Intel corporate configuration")
            intel_config = enterprise_dir / "config" / "config.yaml"
            intel_src = project_root / "config" / "config_intel.yaml"
            if intel_src.exists():
                shutil.copy2(intel_src, intel_config)

        # Create installation script
        install_script = enterprise_dir / "install.py"
        create_enterprise_installer(install_script, logger)

        # Create package
        package_name = "duplicate-finder-enterprise.zip"
        package_path = project_root / package_name

        logger.info(f"Creating enterprise package: {package_name}")
        shutil.make_archive(
            str(package_path.with_suffix("")), "zip", str(enterprise_dir)
        )

        print("✅ Enterprise deployment package created!")
        print(f"Package: {package_path}")
        print("Extract and run install.py on target systems")

        return 0

    except Exception as e:
        logger.error(f"Error during enterprise deployment: {e}")
        return 1


def create_dockerfile(dockerfile_path, logger):
    """Create a basic Dockerfile."""
    dockerfile_content = """# Duplicate File Finder Docker Image
FROM python:3.9-slim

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

# Create non-root user
RUN useradd -m -s /bin/bash appuser && chown -R appuser:appuser /app
USER appuser

# Set entry point
ENTRYPOINT ["python", "main_entry_point.py"]
CMD ["--help"]
"""

    with open(dockerfile_path, "w", encoding="utf-8") as f:
        f.write(dockerfile_content)

    logger.info(f"Created Dockerfile: {dockerfile_path}")


def create_enterprise_installer(install_script_path, logger):
    """Create enterprise installation script."""
    installer_content = '''#!/usr/bin/env python3
"""
Enterprise Installation Script for Duplicate File Finder
"""

import sys
import os
import subprocess
import platform

def main():
    print("🏢 Enterprise Duplicate File Finder Installation")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return 1
    
    print(f"✅ Python {platform.python_version()} detected")
    
    # Install dependencies
    try:
        print("📦 Installing dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return 1
    
    # Validate installation
    try:
        print("🔍 Validating installation...")
        result = subprocess.run([sys.executable, "main_entry_point.py", "validate"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Installation validated")
        else:
            print("⚠️  Installation validation had warnings")
            print(result.stdout)
    except Exception as e:
        print(f"❌ Validation failed: {e}")
        return 1
    
    print("\\n🎉 Installation complete!")
    print("Usage: python main_entry_point.py --help")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
'''

    with open(install_script_path, "w", encoding="utf-8") as f:
        f.write(installer_content)

    logger.info(f"Created enterprise installer: {install_script_path}")
