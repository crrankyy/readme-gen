# readme-gen: AI-Powered README Generator

## Project Description

`readme-gen` is an innovative command-line interface (CLI) application designed to automate the creation of comprehensive and high-quality `README.md` files for your projects. Leveraging the power of the **LangChain framework** and **Google's Gemini Generative AI model**, `readme-gen` intelligently scans your codebase, understands its structure and intent, and then generates a detailed project description, feature list, installation instructions, and more. This tool aims to streamline documentation efforts, ensuring your projects are well-explained and accessible from the start.

## Key Features

*   **AI-Powered Content Generation**: At its core, `readme-gen` uses advanced large language models (specifically Google's Gemini through LangChain) to intelligently analyze your project files and craft relevant, descriptive content for your README.
*   **Intelligent File Scanning**: Systematically scans your project directory, respecting `.gitignore` rules to automatically filter out irrelevant files, build artifacts, and version control directories. This ensures that only meaningful source files are considered for analysis.
*   **Robust File Handling**: Safely reads file content, handling various encodings (primarily UTF-8) and gracefully identifying binary files to prevent errors.
*   **CLI-Driven Workflow**: Provides a user-friendly command-line interface built with `Click`, making it easy to initiate README generation with simple commands.
*   **Self-Correction and Refinement**: The underlying AI logic includes capabilities for critiquing generated content, refining descriptions, and performing safety checks to produce high-quality, polished READMEs.
*   **Rich Terminal Output**: Utilizes the `rich` library to provide beautiful, informative, and interactive feedback during the generation process, enhancing the user experience.
*   **Model Discovery Utility**: Includes a standalone script (`list_models.py`) to help developers list and verify available Google Generative AI models, aiding in configuration and troubleshooting.

## Installation

To get `readme-gen` up and running, follow these steps:

### Prerequisites

*   **Python 3.9+**: Ensure you have a compatible Python version installed.
*   **Google API Key**: An API key for Google Generative AI services (e.g., Gemini). You can obtain one from the [Google AI Studio](https://aistudio.google.com/app/apikey).

### Steps

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-username/readme-gen.git # Replace with actual repo URL
    cd readme-gen
    ```

2.  **Set up a Virtual Environment (Recommended)**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate # On Windows: .venv\Scripts\activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
    *Alternatively, if you prefer using Poetry (as hinted by `pyproject.toml`):*
    ```bash
    # Install Poetry if you haven't already: pip install poetry
    poetry install
    poetry shell
    ```

4.  **Configure your Google API Key**:
    Set your Google API key as an environment variable. This is crucial for the AI model to function.
    ```bash
    export GOOGLE_API_KEY="YOUR_GEMINI_API_KEY_HERE"
    # On Windows (PowerShell): $env:GOOGLE_API_KEY="YOUR_GEMINI_API_KEY_HERE"
    # On Windows (CMD): set GOOGLE_API_KEY=YOUR_GEMINI_API_KEY_HERE
    ```

## Usage

### Generating a README

You can run the `readme-gen` application using the `run.py` script from the project root.

```bash
python run.py --path ./my_project --output ./my_project/README.md
```
*   Replace `./my_project` with the path to the codebase you want to document.
*   Replace `./my_project/README.md` with the desired output path and filename for the generated README.

**Example: Generating a README for the current directory**
```bash
python run.py --path . --output README.md
```

### Listing Available Google Generative AI Models

To check which Google Generative AI models are accessible with your configured API key, you can use the `list_models.py` utility script:

```bash
python list_models.py
```
This will print a list of models that support content generation.

## Project Structure Overview

Here's a brief overview of the key files and their roles within the `readme-gen` project:

*   **`run.py`**: The primary entry point for the application, responsible for setting up the environment and launching the CLI.
*   **`requirements.txt`**: Specifies all Python library dependencies required for the project to run correctly, ensuring a consistent environment.
*   **`pyproject.toml`**: The central configuration file defining project metadata (name, version, description, author), dependencies, the Poetry build system, and the `readme-gen` CLI entry point.
*   **`list_models.py`**: A utility script to discover and list available Google Generative AI models based on the configured API key.
*   **`src/readme_gen/scanner.py`**: Handles the discovery and preparation of project files. It systematically scans directories, applies `.gitignore` rules, and safely reads file content.
*   **`src/readme_gen/analyzer.py`**: (Note: The summary for this file was unavailable due to an external error, but its role is inferred from `main.py`). This module is crucial for the AI-driven logic, responsible for selecting relevant files, analyzing their content, generating README sections using the AI model, and facilitating self-correction and refinement of the generated text.
*   **`src/readme_gen/main.py`**: The core application logic and command-line interface orchestrator. It ties together the `scanner` and `analyzer` components, handles argument parsing, executes the README generation workflow, and provides rich user feedback through the terminal.