"""Main system interface for ASIS:ANRIL."""

import asyncio
from typing import Optional, List, Dict, Any
from collections import deque
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.live import Live
from rich.table import Table

from agents import MoleAgent, RumerAgent, BaseAgent
from memory import MemoStore
from .command_parser import CommandParser, Command, SpecialCommand, SendToTarget
from .terminal_manager import TerminalManager, TerminalResult


class SystemInterface:
    """Main system interface that orchestrates agents and command execution."""
    
    def __init__(self, mission_id: Optional[str] = None):
        """
        Initialize system interface.
        
        Args:
            mission_id: Optional mission ID for memo storage
        """
        self.console = Console()
        self.mole = MoleAgent()
        self.rumer = RumerAgent()
        self.current_agent: BaseAgent = self.mole
        self.memo_store = MemoStore(mission_id=mission_id)
        self.terminal_manager = TerminalManager()
        self.command_parser = CommandParser()
        self.mission_active = False
        self.mission_complete = False
    
    async def start_mission(
        self,
        mission: str,
        starting_agent: str = "mole",
        context: Optional[str] = None
    ):
        """
        Start a new mission.
        
        Args:
            mission: Mission description
            starting_agent: Agent to start with ('mole' or 'rumer')
            context: Optional additional context
        """
        self.mission_active = True
        self.mission_complete = False
        
        # Set starting agent
        if starting_agent.lower() == "rumer":
            self.current_agent = self.rumer
        else:
            self.current_agent = self.mole
        
        # Display mission start
        self.console.print(Panel(
            f"[bold cyan]MISSION INITIATED[/bold cyan]\n\n"
            f"[yellow]Objective:[/yellow] {mission}\n"
            f"[yellow]Starting Agent:[/yellow] {self.current_agent.name.upper()}\n"
            f"[yellow]Mission ID:[/yellow] {self.memo_store.mission_id}",
            title="ASIS:ANRIL",
            border_style="cyan"
        ))
        
        # Start mission loop
        await self._mission_loop(mission, context)
    
    async def _mission_loop(self, mission: str, context: Optional[str] = None):
        """Main mission execution loop."""
        current_mission = mission
        memo_data = None
        
        while self.mission_active and not self.mission_complete:
            # Get agent response
            self.console.print(f"\n[bold green]>>> {self.current_agent.name.upper()} PROCESSING...[/bold green]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            ) as progress:
                task = progress.add_task(f"{self.current_agent.name.upper()} thinking...", total=None)
                
                response = await self.current_agent.process_mission(
                    mission=current_mission,
                    context=context,
                    memo_data=memo_data
                )
                
                progress.remove_task(task)
            
            # Display agent response
            self.console.print(Panel(
                response,
                title=f"{self.current_agent.name.upper()} Response",
                border_style="green"
            ))
            
            # Parse and execute commands
            commands = self.command_parser.parse_agent_response(response)
            
            if commands:
                await self._execute_commands(commands)
            else:
                # No commands, wait for user input or end
                self.console.print("[yellow]No commands detected. Waiting for input...[/yellow]")
                break
    
    async def _execute_commands(self, commands: List[Command]):
        """
        Execute parsed commands.
        
        Args:
            commands: List of Command objects to execute
        """
        for command in commands:
            if command.is_special:
                await self._handle_special_command(command)
            else:
                await self._handle_regular_command(command)
    
    async def _handle_special_command(self, command: Command):
        """Handle special system commands."""
        if command.special_type == SpecialCommand.DONE:
            self.console.print(Panel(
                "[bold green]Mission marked as COMPLETE by agent[/bold green]",
                border_style="green"
            ))
            self.mission_complete = True
            self.mission_active = False
        
        elif command.special_type == SpecialCommand.MEMO:
            # Store memo
            memo = self.memo_store.add_memo(
                agent=self.current_agent.name,
                content=command.special_data
            )
            self.console.print(f"[cyan]📝 MEMO stored: {command.special_data[:100]}...[/cyan]")
        
        elif command.special_type == SpecialCommand.TO_RUMER:
            # Switch to Rumer
            self.console.print(Panel(
                f"[bold yellow]Transferring control to RUMER[/bold yellow]\n"
                f"Sub-mission: {command.special_data}",
                border_style="yellow"
            ))
            self.current_agent = self.rumer
            
            # Prepare memo data for Rumer
            memo_data = self.memo_store.get_all_memos_text()
            
            # Process with Rumer
            await self._mission_loop(command.special_data, memo_data)
        
        elif command.special_type == SpecialCommand.TO_MOLE:
            # Switch to Mole
            self.console.print(Panel(
                f"[bold yellow]Transferring control to MOLE[/bold yellow]\n"
                f"Sub-mission: {command.special_data}",
                border_style="yellow"
            ))
            self.current_agent = self.mole
            
            # Prepare memo data for Mole
            memo_data = self.memo_store.get_all_memos_text()
            
            # Process with Mole
            await self._mission_loop(command.special_data, memo_data)
    
    async def _handle_regular_command(self, command: Command):
        """Handle regular terminal commands."""
        self.console.print(f"\n[bold blue]Executing command on {command.send_to.value}:[/bold blue]")
        self.console.print(f"[dim]{command.body}[/dim]\n")

        # Create a deque to store last 10 lines
        output_buffer = deque(maxlen=10)
        live_display = None

        def output_callback(line: str):
            """Callback for streaming output."""
            output_buffer.append(line)

        def create_preview_panel():
            """Create a panel showing the last 10 lines."""
            if not output_buffer:
                content = "[dim]Waiting for output...[/dim]"
            else:
                content = "\n".join(output_buffer)

            return Panel(
                content,
                title="[cyan]Live Output Preview (last 10 lines)[/cyan]",
                border_style="cyan",
                height=12  # 10 lines + border
            )

        # Execute command with live preview
        try:
            with Live(create_preview_panel(), console=self.console, refresh_per_second=4) as live:
                live_display = live

                # Update the display as output comes in
                async def update_display():
                    while True:
                        live.update(create_preview_panel())
                        await asyncio.sleep(0.25)

                # Start the display updater
                update_task = asyncio.create_task(update_display())

                try:
                    # Execute command with callback
                    result = await self.terminal_manager.execute_command(
                        command=command.body,
                        target=command.send_to,
                        output_callback=output_callback
                    )
                finally:
                    # Stop the updater
                    update_task.cancel()
                    try:
                        await update_task
                    except asyncio.CancelledError:
                        pass

        except Exception as e:
            self.console.print(f"[red]Error during command execution: {e}[/red]")
            # Create a minimal error result
            from datetime import datetime
            result = TerminalResult(
                terminal_id="error",
                command=command.body,
                stdout="",
                stderr=str(e),
                return_code=-1,
                execution_time=0.0,
                timestamp=datetime.now().isoformat(),
                success=False
            )

        # Display final result
        self.console.print()  # Add spacing
        self._display_terminal_result(result)

        # Send result back to agent
        await self._send_result_to_agent(result)
    
    def _display_terminal_result(self, result: TerminalResult):
        """Display terminal execution result."""
        status_color = "green" if result.success else "red"
        status_text = "SUCCESS" if result.success else "FAILED"
        
        output_text = f"[bold {status_color}]{status_text}[/bold {status_color}]\n\n"
        
        if result.stdout:
            output_text += f"[cyan]Output:[/cyan]\n{result.stdout}\n"
        
        if result.stderr:
            output_text += f"[red]Errors:[/red]\n{result.stderr}\n"
        
        output_text += f"\n[dim]Execution time: {result.execution_time:.2f}s[/dim]"
        
        self.console.print(Panel(
            output_text,
            title=f"Terminal Result ({result.terminal_id[:8]})",
            border_style=status_color
        ))
    
    async def _send_result_to_agent(self, result: TerminalResult):
        """Send command result back to agent for analysis."""
        feedback = f"Command execution completed:\n{result.stdout}"
        if result.stderr:
            feedback += f"\nErrors: {result.stderr}"
        
        # Get agent's analysis
        response = await self.current_agent.process_feedback(
            feedback=feedback,
            command_results=[result.to_dict()]
        )
        
        # Display agent's analysis
        self.console.print(Panel(
            response,
            title=f"{self.current_agent.name.upper()} Analysis",
            border_style="magenta"
        ))
        
        # Check for new commands in response
        commands = self.command_parser.parse_agent_response(response)
        if commands:
            await self._execute_commands(commands)
    
    def get_mission_summary(self) -> Dict[str, Any]:
        """Get summary of current mission."""
        return {
            'mission_id': self.memo_store.mission_id,
            'current_agent': self.current_agent.name,
            'mission_active': self.mission_active,
            'mission_complete': self.mission_complete,
            'memos': self.memo_store.export_mission_log()
        }
    
    def export_mission(self, filepath: str):
        """Export mission data to file."""
        import json
        summary = self.get_mission_summary()
        
        with open(filepath, 'w') as f:
            json.dump(summary, f, indent=2)
        
        self.console.print(f"[green]Mission exported to {filepath}[/green]")

