"""
Dependency installer for ai-assisted-workflows scriptable workflows.

Handles cross-platform installation of required Python packages.
"""

import re
import sys
from pathlib import Path

# Import cross-platform utilities (package root must be on PYTHONPATH)
from core.utils.cross_platform import (
    CommandExecutor,
    DependencyChecker,
    PlatformDetector,
)


class DependencyInstaller:
    """Handle installation of Python dependencies."""

    def __init__(self):
        self.platform = PlatformDetector.get_platform()
        self.python_cmd = PlatformDetector.get_python_command()
        self.requirements_file = Path(__file__).parent / "requirements.txt"

    def check_python_version(self) -> bool:
        """Check if Python version meets requirements."""
        if not DependencyChecker.check_python_version():
            print("❌ Python 3.11 or higher is required")
            print(f"Current version: {sys.version}")
            return False

        print(f"✅ Python version OK: {sys.version.split()[0]}")
        return True

    def check_pip_available(self) -> bool:
        """Check if pip is available."""
        try:
            returncode, stdout, stderr = CommandExecutor.run_command(
                [self.python_cmd, "-m", "pip", "--version"]
            )
            if returncode == 0:
                print(f"✅ Pip available: {stdout.strip().split()[1]}")
                return True
            else:
                print("❌ Pip not available")
                return False
        except Exception as e:
            print(f"❌ Error checking pip: {e}")
            return False

    def install_package(self, package: str) -> tuple[bool, str]:
        """
        Install a single package.

        Args:
            package: Package specification (e.g., "requests>=2.25.0")

        Returns
        -------
            Tuple of (success, message)
        """
        print(f"📦 Installing {package}...")

        returncode, stdout, stderr = CommandExecutor.run_command(
            [self.python_cmd, "-m", "pip", "install", package], timeout=300
        )  # 5 minute timeout for installations

        if returncode == 0:
            print(f"✅ Successfully installed {package}")
            return True, "Success"
        else:
            error_msg = stderr or stdout or "Unknown error"
            print(f"❌ Failed to install {package}: {error_msg}")
            return False, error_msg

    def install_from_requirements(self) -> tuple[bool, list[str]]:
        """
        Install all packages from requirements.txt.

        Returns
        -------
            Tuple of (all_success, failed_packages)
        """
        if not self.requirements_file.exists():
            print(f"❌ Requirements file not found: {self.requirements_file}")
            return False, ["requirements.txt not found"]

        print(f"📋 Installing from {self.requirements_file}")

        returncode, stdout, stderr = CommandExecutor.run_command(
            [
                self.python_cmd,
                "-m",
                "pip",
                "install",
                "-r",
                str(self.requirements_file),
            ],
            timeout=600,
        )  # 10 minute timeout

        if returncode == 0:
            print("✅ All packages installed successfully")
            return True, []
        else:
            error_msg = stderr or stdout or "Unknown error"
            print(f"❌ Installation failed: {error_msg}")
            return False, [error_msg]

    def upgrade_pip(self) -> bool:
        """Upgrade pip to latest version."""
        print("🔄 Upgrading pip...")

        returncode, stdout, stderr = CommandExecutor.run_command(
            [self.python_cmd, "-m", "pip", "install", "--upgrade", "pip"], timeout=300
        )

        if returncode == 0:
            print("✅ Pip upgraded successfully")
            return True
        else:
            print(f"⚠️ Pip upgrade failed (continuing anyway): {stderr}")
            return False

    def verify_installation(self) -> tuple[bool, list[str]]:
        """
        Verify that critical packages are installed and working.

        Returns
        -------
            Tuple of (all_verified, missing_packages)
        """
        print("\n🔍 Verifying installations...")
        required_packages = self._load_required_packages()

        if not required_packages:
            print("⚠️ No Python packages declared in requirements; skipping verification.")
            return True, []

        missing: list[str] = []
        for package in required_packages:
            version = DependencyChecker.get_package_version(package)
            if version is None:
                print(f"❌ {package} - MISSING")
                missing.append(package)
            elif version:
                print(f"✅ {package} - v{version}")
            else:
                print(f"✅ {package} - Installed (version unknown)")

        return len(missing) == 0, missing

    def _load_required_packages(self) -> list[str]:
        """Parse requirement specifiers into package names for verification."""
        if not self.requirements_file.exists():
            return []

        requirement_pattern = re.compile(r"^[A-Za-z0-9_.-]+")
        packages: list[str] = []

        for raw_line in self.requirements_file.read_text().splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            # Remove inline comments
            if "#" in line:
                line = line.split("#", 1)[0].strip()
                if not line:
                    continue

            match = requirement_pattern.match(line)
            if not match:
                continue

            package = match.group(0)
            if package not in packages:
                packages.append(package)

        return packages

    def install_all(self) -> bool:
        """
        Complete installation process.

        Returns
        -------
            True if installation successful, False otherwise
        """
        print("🚀 AI Assisted Workflows - Dependency Installation")
        print("=" * 60)

        # Check prerequisites
        if not self.check_python_version():
            return False

        if not self.check_pip_available():
            print("💡 Try installing pip with: python -m ensurepip --upgrade")
            return False

        # Upgrade pip first
        self.upgrade_pip()

        # Install dependencies
        success, failures = self.install_from_requirements()

        if not success:
            print("\n❌ Installation failed with errors:")
            for failure in failures:
                print(f"  - {failure}")
            return False

        # Verify installation
        verified, missing = self.verify_installation()

        if verified:
            print("\n🎉 Installation completed successfully!")
            print("All required packages are installed and ready to use.")
            return True
        else:
            print("\n⚠️ Installation completed but some packages are missing:")
            for package in missing:
                print(f"  - {package}")
            print("You may need to install these manually.")
            return False

    def print_platform_info(self):
        """Print platform-specific information."""
        print("\n🖥️ Platform Information:")
        print(f"  OS: {self.platform}")
        print(f"  Python: {self.python_cmd}")
        print(f"  Python version: {sys.version.split()[0]}")

        # Platform-specific notes
        if self.platform == "windows":
            print("\n📝 Windows Notes:")
            print("  - Some packages may require Microsoft Visual C++ Build Tools")
            print("  - py-spy is not available on Windows")
        elif self.platform == "macos":
            print("\n📝 macOS Notes:")
            print("  - All packages should install without issues")
            print("  - Xcode Command Line Tools may be required for some packages")
        elif self.platform == "linux":
            print("\n📝 Linux Notes:")
            print(
                "  - Some packages may require system dependencies (e.g., gcc, python3-dev)"
            )


def main():
    """Run installation process."""
    installer = DependencyInstaller()

    # Print platform info
    installer.print_platform_info()

    # Confirm installation
    print(
        "\n❓ Do you want to install AI Assisted Workflows analysis dependencies? (y/n): ",
        end="",
    )
    response = input().strip().lower()

    if response not in ["y", "yes"]:
        print("Installation cancelled.")
        return False

    # Run installation
    success = installer.install_all()

    if success:
        print("\n🎯 Next Steps:")
        print("1. Run analysis scripts from .github/scripts/analyze/")
        print("2. Check the workflow files in .github/workflows/analyze/")
        print("3. See documentation for usage examples")
        return True
    else:
        print("\n🔧 Troubleshooting:")
        print("1. Ensure Python 3.11+ is installed")
        print("2. Check internet connectivity")
        print("3. Try running: python -m pip install --upgrade pip")
        print("4. Install system dependencies if needed")
        return False


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
