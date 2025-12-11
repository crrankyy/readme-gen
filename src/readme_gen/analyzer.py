import os
from typing import List, Dict
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from .utils import rate_limit

# Initialize LLM
# Expects GOOGLE_API_KEY environment variable
class MockGemini:
    """
    Simulates the behavior of ChatGoogleGenerativeAI for testing.
    """
    def __init__(self, model: str = "mock", temperature: float = 0.0, google_api_key: str = None):
        pass

    def invoke(self, input_dict: Dict) -> str:
        """
        Returns plausible mock responses based on input.
        """
        # Determine likely caller based on keys
        if "file_path" in input_dict:
            return f"[MOCK] Summary for {input_dict['file_path']}: This file appears to contain Python code related to the readme-gen project."
        elif "file_list" in input_dict:
            # Planning step - return a list string
            return '["src/readme_gen/main.py", "src/readme_gen/analyzer.py"]'
        elif "readme_content" in input_dict and "critique" in input_dict:
             return f"[MOCK] Refined README based on critique.\n\n{input_dict['readme_content']}\n\n(Changes simulated)"
        elif "readme_content" in input_dict and "user_request" in input_dict:
            return f"[MOCK] Updated README based on request: {input_dict['user_request']}\n\n{input_dict['readme_content']}"
        elif "readme_content" in input_dict:
             # Safety check or Critique
             # Identify which by the instruction... hard to tell exactly without more context, 
             # but we can guess.
             # Actually prompts are piped so the input to LLM is the PROMPT string, not these dicts directly 
             # unless we mock the whole chain. 
             # Wait, `get_llm` returns the LLM object, which is used in `prompt | llm`. 
             # So LLM receives a String (PromptValue) usually.
             pass
        return "[MOCK] Generated Content."

    # To be compatible with LangChain's pipeline (prompt | llm), 
    # it needs to be a Runnable or accept invoke(str).
    # The current code sets `chain = prompt | llm | StrOutputParser()`.
    # So `llm.invoke` receives the output of `prompt`, which is a String/PromptValue.
    # And returns a message that StrOutputParser can parse (usually an AIMessage).
    
    def __call__(self, input_val):
        from langchain_core.messages import AIMessage
        return AIMessage(content=self._generate_response(str(input_val)))

    def invoke(self, input_val, config=None, **kwargs):
        from langchain_core.messages import AIMessage
        return AIMessage(content=self._generate_response(str(input_val)))
        
    def _generate_response(self, prompt_str: str) -> str:
        if "Select the files that are MOST relevant" in prompt_str:
             return '["src/readme_gen/main.py", "src/readme_gen/analyzer.py", "pyproject.toml"]'
        if "Analyze the following file" in prompt_str:
            return "This file contains critical logic for the application. [Mock Summary]"
        if "Create a comprehensive README" in prompt_str:
            return "# Mock Project\n\nThis is a generated mock README.\n\n## Features\n- Mock feature 1\n- Mock feature 2"
        if "Check for any security risks" in prompt_str:
            return "SAFE" # Default to safe
        if "Compare the generated README" in prompt_str:
            return "LGTM" # Default to correct
        if "Rewrite the README" in prompt_str:
             return "# Mock Project (Refined)\n\nThis is a refined mock README."
        return "[MOCK] Generic Response"

def get_llm():
    if os.environ.get("README_GEN_MOCK") == "true":
        return MockGemini()

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable not found. Please set it to use this tool.")
    return ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.1, google_api_key=api_key)

FILE_SUMMARY_TEMPLATE = """
You are an expert code documenter. Analyze the following file content and provide a concise summary of what it does, its key classes/functions, and its role in the project.

File Path: {file_path}

Content:
{content}

Summary:
"""

README_TEMPLATE = """
You are a technical writer. Create a comprehensive README.md for the following project based on the provided file summaries. 

Project Structure & Summaries:
{file_summaries}

The README should include:
1. Project Title (Infer from context or use generic if unclear)
2. Description
3. Key Features
4. Installation/Usage (Infer from files like requirements.txt, pyproject.toml, package.json etc)
5. Project Structure Overview

Format in Markdown.
Format in Markdown.
"""

SAFETY_CHECK_TEMPLATE = """
Analyze the following project summaries and the generated README.
Check for any security risks, specifically if the code uses API keys, secrets, or credentials, but the README does NOT have a security disclaimer or setup instructions for them.

Project Summaries:
{file_summaries}

Current README:
{readme_content}

If a risk is found, return a SHORT, CONCISE question to ask the user (e.g., "I noticed you have an API key in the code. Should I add a Security section?").
If no risks found, return "SAFE".
"""

UPDATE_README_TEMPLATE = """
You are a technical editor. Update the following README based on the user's request.
Keep the existing structure but add the requested section or information.

Current README:
{readme_content}

User Request/Context:
{user_request}

Updated README:
"""

CRITIQUE_TEMPLATE = """
You are a strict code reviewer. Compare the generated README with the project file summaries.

Project Summaries:
{file_summaries}

Generated README:
{readme_content}

Identify any "Hallucinations" (features mentioned in README that are NOT in the summaries) or "Missing Critical Information" (e.g., installation steps implied by requirements.txt but missing in README).

If the README is accurate and complete, return "LGTM".
If there are issues, list them strictly as bullet points.
"""

REFINE_TEMPLATE = """
You are a technical editor. Rewrite the README to address the following critique.
Do NOT remove valid information, only correct hallucinations or add missing critical details.

Critique:
{critique}

Current README:
{readme_content}

Refined README:
"""

PLANNING_TEMPLATE = """
You are a senior developer. You need to write a README for a project.
Below is the list of files in the project.

File List:
{file_list}

Select the files that are MOST relevant for understanding the project's purpose, architecture, and usage (e.g., source code, configs, dependency files).
Ignore generic files, deep tests, or assets unless critical.

Return the list of selected file paths as a Python list of strings. nothing else.
Example: ["src/main.py", "pyproject.toml"]
"""

def analyze_file(file_path: str, content: str) -> str:
    """
    Generate a summary for a single file.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(FILE_SUMMARY_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    # Truncate content if too large (naive truncation for now)
    # Gemini has a large context window but let's be safe-ish or just rely on it.
    # 30k chars is arguably safe for Gemini 1.5/Pro.
    
    truncated_content = content[:30000] 
    
    try:
        @rate_limit
        def invoke_chain():
             return chain.invoke({"file_path": file_path, "content": truncated_content})
        summary = invoke_chain()
        return f"File: {file_path}\nSummary: {summary}\n"
    except Exception as e:
        return f"File: {file_path}\nError analyzing: {str(e)}\n"

def generate_readme_content(file_summaries: List[str]) -> str:
    """
    Generate the final README content from all file summaries.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(README_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    combined_summaries = "\n".join(file_summaries)
    
    # Apply rate limit before invoking
    @rate_limit
    def invoke_chain():
        return chain.invoke({"file_summaries": combined_summaries})

    return invoke_chain()

def check_safety(file_summaries: List[str], readme_content: str) -> str:
    """
    Check for security risks and return a question for the user if any found.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(SAFETY_CHECK_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    combined_summaries = "\n".join(file_summaries)
    
    @rate_limit
    def invoke_chain():
        return chain.invoke({
            "file_summaries": combined_summaries, 
            "readme_content": readme_content
        }).strip()
        
    return invoke_chain()

def update_readme(readme_content: str, user_request: str) -> str:
    """
    Update the README based on user request.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(UPDATE_README_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    @rate_limit
    def invoke_chain():
        return chain.invoke({
            "readme_content": readme_content,
            "user_request": user_request
        })
    return invoke_chain()

def critique_readme(file_summaries: List[str], readme_content: str) -> str:
    """
    Critique the README for accuracy.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(CRITIQUE_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    combined_summaries = "\n".join(file_summaries)
    
    @rate_limit
    def invoke_chain():
        return chain.invoke({
            "file_summaries": combined_summaries, 
            "readme_content": readme_content
        }).strip()
    return invoke_chain()

def refine_readme(readme_content: str, critique: str) -> str:
    """
    Refine the README based on critique.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(REFINE_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    @rate_limit
    def invoke_chain():
        return chain.invoke({
            "readme_content": readme_content,
            "critique": critique
        })
    return invoke_chain()

def select_relevant_files(file_list_str: str) -> List[str]:
    """
    Ask LLM to select relevant files from the list.
    """
    llm = get_llm()
    prompt = PromptTemplate.from_template(PLANNING_TEMPLATE)
    chain = prompt | llm | StrOutputParser()
    
    @rate_limit
    def invoke_chain():
        return chain.invoke({"file_list": file_list_str})
    
    result = invoke_chain()
    
    # Simple parsing logic
    import ast
    try:
        # Try to find list brackets
        start = result.find('[')
        end = result.rfind(']') + 1
        if start != -1 and end != -1:
            return ast.literal_eval(result[start:end])
        return []
    except Exception:
        # Fallback: if parsing fails, return empty or handle error
        print(f"DEBUG: Failed to parse file selection: {result}")
        return []
