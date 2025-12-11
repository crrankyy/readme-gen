#!/usr/bin/env python3
import sys
import os

# Add src directory to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from readme_gen.main import cli
except ImportError as e:
    print(f"Error importing readme_gen: {e}")
    print("Ensure dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)

if __name__ == '__main__':
    cli()
