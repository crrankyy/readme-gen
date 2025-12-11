import os
from typing import List, Generator
import pathspec

def load_gitignore(root_path: str) -> pathspec.PathSpec:
    """
    Load .gitignore patterns from the root path.
    """
    gitignore_path = os.path.join(root_path, '.gitignore')
    if os.path.exists(gitignore_path):
        with open(gitignore_path, 'r') as f:
            patterns = f.read().splitlines()
        
        # Add .git directory to ignore by default if not present
        if '.git' not in patterns:
            patterns.append('.git')
        if '.git/' not in patterns:
            patterns.append('.git/')
            
        return pathspec.PathSpec.from_lines('gitwildmatch', patterns)
    else:
        # Default ignore patterns
        return pathspec.PathSpec.from_lines('gitwildmatch', ['.git/', '__pycache__/', '*.pyc', 'venv/', '.env', '.DS_Store'])

def scan_directory(root_path: str) -> List[str]:
    """
    Recursively scan the directory and return a list of file paths,
    respecting .gitignore rules.
    """
    spec = load_gitignore(root_path)
    file_list = []

    for root, dirs, files in os.walk(root_path):
        # Filter directories to visit
        # pathspec check needs relative path from root_path
        
        # Modify dirs in-place to skip ignored directories
        i = 0
        while i < len(dirs):
            d = dirs[i]
            rel_dir = os.path.relpath(os.path.join(root, d), root_path)
            # Add trailing slash for directory matching
            if spec.match_file(rel_dir + '/'):
                dirs.pop(i)
            else:
                i += 1
                
        for file in files:
            rel_file = os.path.relpath(os.path.join(root, file), root_path)
            if not spec.match_file(rel_file):
                file_list.append(os.path.join(root, file))
                
    return file_list

def read_file_content(file_path: str) -> str:
    """
    Read content of a file, handling encoding errors safely.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        return f"[BINARY FILE OR ENCODING ERROR: {os.path.basename(file_path)}]"
    except Exception as e:
        return f"[ERROR READING FILE: {str(e)}]"

def generate_tree_representation(files: List[str]) -> str:
    """
    Generate a simple tree-like string representation of the file list.
    """
    return "\n".join(files)
