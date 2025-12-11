import os
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from .analyzer import analyze_file, generate_readme_content, check_safety, update_readme, critique_readme, refine_readme, select_relevant_files
from .scanner import scan_directory, read_file_content, generate_tree_representation

console = Console()

@click.command()
@click.option('--path', '-p', default='.', help='Path to the codebase directory.')
@click.option('--output', '-o', default='README.md', help='Output file name.')
@click.option('--mock', '-m', is_flag=True, help='Enable mock mode for testing (no API calls).')
def cli(path: str, output: str, mock: bool):
    """
    Automated README Generator.
    Scans the codebase and generates a README.md using Gemini.
    """
    if mock:
        os.environ["README_GEN_MOCK"] = "true"
        console.print("[bold magenta]MOCK MODE ENABLED: No API calls will be made.[/bold magenta]")

    path = os.path.abspath(path)
    if not os.path.exists(path):
        console.print(f"[bold red]Error:[/bold red] Path '{path}' does not exist.")
        return

    console.print(Panel(f"Scanning codebase at: [bold blue]{path}[/bold blue]", title="Readme Gen"))

    # Step 1: Scan files
    try:
        with console.status("[bold green]Scanning directory..."):
            files = scan_directory(path)
        console.print(f"[green]Found {len(files)} files to analyze.[/green]")
    except Exception as e:
        console.print(f"[bold red]Error scanning directory:[/bold red] {str(e)}")
        return

    if not files:
        console.print("[yellow]No files found to analyze.[/yellow]")
        return

    # Step 1.5: Smart Ingestion (Planning)
    console.print("[bold yellow]Planning: Selecting relevant files...[/bold yellow]")
    try:
        # Convert absolute paths to relative for LLM
        rel_files = [os.path.relpath(f, path) for f in files]
        tree_str = generate_tree_representation(rel_files)
        
        with console.status("[bold green]Planning: AI is selecting relevant files..."):
            selected_rel_files = select_relevant_files(tree_str)
        
        # Mapping back to absolute paths
        files_to_analyze = []
        for rf in selected_rel_files:
            abs_path = os.path.join(path, rf)
            if os.path.exists(abs_path):
                files_to_analyze.append(abs_path)
        
        if not files_to_analyze:
            console.print("[yellow]Plan returned no files. Fallback to All files.[/yellow]")
            files_to_analyze = files
        else:
            console.print(f"[green]Selected {len(files_to_analyze)}/{len(files)} files for analysis.[/green]")
            for f in files_to_analyze:
                 console.print(f"- {os.path.basename(f)}")
                 
    except Exception as e:
         console.print(f"[bold red]Error during planning:[/bold red] {str(e)}")
         files_to_analyze = files # Fallback

    # Step 2: Analyze files
    summaries = []
    # Step 2: Analyze files
    summaries = []
    console.print(f"[bold]Analyzing {len(files_to_analyze)} files...[/bold]")
    
    for file_path in files_to_analyze:
        filename = os.path.basename(file_path)
        with console.status(f"[cyan]Analyzing {filename}..."):
            content = read_file_content(file_path)
            # Skip empty or unreadable
            if not content or content.startswith("[BINARY"):
                console.print(f"[dim]○ {filename} (Skipped)[/dim]")
                continue
                
            # Relative path for context
            rel_path = os.path.relpath(file_path, path)
            summary = analyze_file(rel_path, content)
            summaries.append(summary)
        
        # Success output
        console.print(f"[green]● {filename}[/green]")

    # Step 3: Generate README
    # console.print("[bold yellow]Generating README...[/bold yellow]") # Removed redundant print
    try:
        with console.status("[bold blue]Generating README content..."):
             readme_content = generate_readme_content(summaries)
    except Exception as e:
        console.print(f"[bold red]Error generating README:[/bold red] {str(e)}")
        return

    # Step 3.1: Reflection/Critique Loop
    # console.print("[bold yellow]Reviewing generated content (Self-Correction)...[/bold yellow]")
    try:
        with console.status("[bold purple]Critic Agent is reviewing the README..."):
            critique = critique_readme(summaries, readme_content)
        if critique != "LGTM":
            console.print(Panel(f"[bold red]Critique:[/bold red]\n{critique}", title="Reviewer Feedback"))
            with console.status("[bold yellow]Refining README based on critique..."):
                readme_content = refine_readme(readme_content, critique)
            console.print("[green]README refined.[/green]")
        else:
            console.print("[green]Review passed (LGTM).[/green]")
    except Exception as e:
        console.print(f"[bold red]Error during reflection:[/bold red] {str(e)}")


    # Step 3.5: Safety Check
    # console.print("[bold yellow]Performing safety check...[/bold yellow]")
    try:
        with console.status("[bold red]Performing security audit..."):
            safety_result = check_safety(summaries, readme_content)
            if safety_result != "SAFE":
                console.print(f"[bold red]Safety Warning:[/bold red] {safety_result}")
                if click.confirm("Do you want to address this?"):
                    with console.status("[yellow]Updating README with security info..."):
                        readme_content = update_readme(readme_content, safety_result)
                    console.print("[green]README updated.[/green]")
    except Exception as e:
        console.print(f"[bold red]Error during safety check:[/bold red] {str(e)}")

    # Step 4: Write output
    output_path = os.path.join(path, output)
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        console.print(Panel(f"Successfully generated [bold green]{output}[/bold green]!", title="Success", border_style="green"))
    except Exception as e:
        console.print(f"[bold red]Error writing file:[/bold red] {str(e)}")

if __name__ == '__main__':
    cli()
