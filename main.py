#!/usr/bin/env python3
"""
ASIS:ANRIL - Axel Sub Isolated System: Automatic NetRunner Interface LLM
Main entry point for the dual-agent security research system.
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

from core import SystemInterface
from config import get_settings

app = typer.Typer(
    name="ASIS:ANRIL",
    help="Dual-agent AI system for security research and reconnaissance"
)
console = Console()


def display_banner():
    """Display ASIS:ANRIL banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║               █████╗ ███████╗██╗███████╗                  ║
    ║              ██╔══██╗██╔════╝██║██╔════╝                  ║
    ║              ███████║███████╗██║███████╗                  ║
    ║              ██╔══██║╚════██║██║╚════██║                  ║
    ║              ██║  ██║███████║██║███████║                  ║
    ║              ╚═╝  ╚═╝╚══════╝╚═╝╚══════╝                  ║
    ║                                                           ║
    ║                      ANRIL v3.0                           ║
    ║        Automatic NetRunner Interface LLM                  ║
    ║                                                           ║
    ║              🕵️  MOLE  |  RUMER  🎯                       ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    
    [bold yellow]⚠️  WARNING: Use responsibly and only on authorized systems[/bold yellow]
    """
    console.print(Panel(banner, border_style="cyan", padding=(1, 2)))


@app.command()
def mission(
    description: str = typer.Argument(..., help="Mission description"),
    agent: str = typer.Option("mole", "--agent", "-a", help="Starting agent (mole/rumer)"),
    context: Optional[str] = typer.Option(None, "--context", "-c", help="Additional context"),
    mission_id: Optional[str] = typer.Option(None, "--mission-id", "-m", help="Mission ID for resuming"),
    export: Optional[str] = typer.Option(None, "--export", "-e", help="Export mission to file after completion")
):
    """
    Start a new mission or resume an existing one.
    
    Example:
        asis-anril mission "Gather information about example.com" --agent mole
    """
    display_banner()
    
    # Validate agent
    if agent.lower() not in ["mole", "rumer"]:
        console.print("[red]Error: Agent must be 'mole' or 'rumer'[/red]")
        raise typer.Exit(1)
    
    # Run mission
    asyncio.run(run_mission(description, agent.lower(), context, mission_id, export))


@app.command()
def interactive(
    agent: str = typer.Option("mole", "--agent", "-a", help="Starting agent (mole/rumer)"),
    mission_id: Optional[str] = typer.Option(None, "--mission-id", "-m", help="Mission ID")
):
    """
    Start interactive mode for continuous missions.
    
    Example:
        asis-anril interactive --agent mole
    """
    display_banner()
    
    console.print("[bold cyan]Interactive Mode[/bold cyan]")
    console.print("Type 'exit' or 'quit' to end session\n")
    
    asyncio.run(run_interactive(agent.lower(), mission_id))


@app.command()
def info():
    """Display system information and configuration."""
    display_banner()
    
    settings = get_settings()
    
    info_text = f"""
[bold cyan]System Configuration[/bold cyan]

[yellow]XAI API:[/yellow]
  Model: {settings.xai.model}
  API Base: {settings.xai.api_base}
  API Key: {'*' * 20}{settings.xai.api_key[-8:] if settings.xai.api_key else 'NOT SET'}

[yellow]Docker:[/yellow]
  Container: {settings.docker.container_name}
  Image: {settings.docker.image}

[yellow]System:[/yellow]
  Local Shell: {settings.system.local_shell}
  Max Parallel Terminals: {settings.system.max_parallel_terminals}
  Terminal Timeout: {settings.system.terminal_timeout}s

[yellow]Memory:[/yellow]
  Memo Storage: {settings.memory.memo_storage_path}
  Mission Logs: {settings.memory.mission_log_path}

[yellow]Agents:[/yellow]
  Mole Temperature: {settings.agent.mole_temperature}
  Rumer Temperature: {settings.agent.rumer_temperature}
  Max Tokens: {settings.agent.max_tokens}
    """
    
    console.print(Panel(info_text, title="ASIS:ANRIL Info", border_style="cyan"))


@app.command()
def test_connection():
    """Test connection to XAI API and Docker."""
    display_banner()
    
    console.print("[bold cyan]Testing Connections...[/bold cyan]\n")
    
    # Test XAI API
    console.print("[yellow]Testing XAI API connection...[/yellow]")
    try:
        from utils import GrokClient
        client = GrokClient()
        console.print("[green]✓ XAI API client initialized[/green]")
    except Exception as e:
        console.print(f"[red]✗ XAI API error: {e}[/red]")
    
    # Test Docker
    console.print("\n[yellow]Testing Docker connection...[/yellow]")
    try:
        import subprocess
        settings = get_settings()
        result = subprocess.run(
            ["docker", "ps", "-a", "--filter", f"name={settings.docker.container_name}"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if settings.docker.container_name in result.stdout:
            console.print(f"[green]✓ Docker container '{settings.docker.container_name}' found[/green]")
        else:
            console.print(f"[yellow]⚠ Docker container '{settings.docker.container_name}' not found[/yellow]")
    except Exception as e:
        console.print(f"[red]✗ Docker error: {e}[/red]")
    
    console.print("\n[bold green]Connection test complete[/bold green]")


async def run_mission(
    description: str,
    agent: str,
    context: Optional[str],
    mission_id: Optional[str],
    export_path: Optional[str]
):
    """Run a single mission."""
    try:
        system = SystemInterface(mission_id=mission_id)
        await system.start_mission(description, starting_agent=agent, context=context)
        
        # Export if requested
        if export_path:
            system.export_mission(export_path)
        
        console.print("\n[bold green]Mission completed[/bold green]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Mission interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        raise


async def run_interactive(agent: str, mission_id: Optional[str]):
    """Run interactive mode."""
    system = SystemInterface(mission_id=mission_id)
    
    try:
        while True:
            # Get mission from user
            console.print("\n[bold cyan]Enter mission (or 'exit' to quit):[/bold cyan]")
            mission = input("> ").strip()
            
            if mission.lower() in ['exit', 'quit', 'q']:
                break
            
            if not mission:
                continue
            
            # Run mission
            await system.start_mission(mission, starting_agent=agent)
            
            # Ask if user wants to continue
            console.print("\n[yellow]Continue with another mission? (y/n)[/yellow]")
            continue_choice = input("> ").strip().lower()
            
            if continue_choice not in ['y', 'yes']:
                break
        
        console.print("\n[bold green]Session ended[/bold green]")
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Session interrupted by user[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        raise


if __name__ == "__main__":
    app()

