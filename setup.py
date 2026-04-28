# Import setup tools for packaging the Python project
from setuptools import setup, find_packages

# Configure package metadata and installation settings
setup(
    name="ccodes",             # Name of the package (used when installing)
    version="0.1",             # Current package version
    packages=find_packages(),  # Automatically find all Python packages (folders with __init__.py)
    py_modules=["cli"],        # Include standalone Python modules (files not inside packages)
    # Define command-line entry points
    # This creates a terminal command after installation
    entry_points={
        "console_scripts": [
            # Command name = module:function
            # Running "ccodes" in terminal will call cli.main()
            "ccodes=cli:main",
        ],
    },
)