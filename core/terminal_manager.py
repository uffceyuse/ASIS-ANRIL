"""Terminal management and command execution."""

import asyncio
import subprocess
import uuid
from typing import Optional, Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime
from collections import deque
from config import get_settings
from .command_parser import SendToTarget


@dataclass
class TerminalResult:
    """Result from terminal command execution."""
    terminal_id: str
    command: str
    stdout: str
    stderr: str
    return_code: int
    execution_time: float
    timestamp: str
    success: bool
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'terminal_id': self.terminal_id,
            'command': self.command,
            'stdout': self.stdout,
            'stderr': self.stderr,
            'return_code': self.return_code,
            'execution_time': self.execution_time,
            'timestamp': self.timestamp,
            'success': self.success
        }


class TerminalManager:
    """Manages terminal execution for different targets."""
    
    def __init__(self):
        """Initialize terminal manager."""
        self.settings = get_settings()
        self.active_terminals: Dict[str, subprocess.Popen] = {}
        self.results: Dict[str, TerminalResult] = {}
    
    async def execute_command(
        self,
        command: str,
        target: SendToTarget,
        timeout: Optional[int] = None,
        output_callback: Optional[Callable[[str], None]] = None
    ) -> TerminalResult:
        """
        Execute a command in the specified target environment.

        Args:
            command: Command to execute
            target: Execution target (zsh-local, bash-blackarch, system)
            timeout: Optional timeout in seconds
            output_callback: Optional callback for streaming output (receives new lines)

        Returns:
            TerminalResult object
        """
        terminal_id = str(uuid.uuid4())
        start_time = asyncio.get_event_loop().time()

        if timeout is None:
            timeout = self.settings.system.terminal_timeout

        try:
            if target == SendToTarget.ZSH_LOCAL:
                result = await self._execute_local_zsh(command, timeout, output_callback)
            elif target == SendToTarget.BASH_BLACKARCH:
                result = await self._execute_blackarch_bash(command, timeout, output_callback)
            elif target == SendToTarget.SYSTEM:
                result = await self._execute_system(command, timeout, output_callback)
            else:
                raise ValueError(f"Unknown target: {target}")

            execution_time = asyncio.get_event_loop().time() - start_time

            terminal_result = TerminalResult(
                terminal_id=terminal_id,
                command=command,
                stdout=result['stdout'],
                stderr=result['stderr'],
                return_code=result['return_code'],
                execution_time=execution_time,
                timestamp=datetime.now().isoformat(),
                success=result['return_code'] == 0
            )

            self.results[terminal_id] = terminal_result
            return terminal_result

        except asyncio.TimeoutError:
            execution_time = asyncio.get_event_loop().time() - start_time
            return TerminalResult(
                terminal_id=terminal_id,
                command=command,
                stdout="",
                stderr=f"Command timed out after {timeout} seconds",
                return_code=-1,
                execution_time=execution_time,
                timestamp=datetime.now().isoformat(),
                success=False
            )
        except Exception as e:
            execution_time = asyncio.get_event_loop().time() - start_time
            return TerminalResult(
                terminal_id=terminal_id,
                command=command,
                stdout="",
                stderr=f"Error executing command: {str(e)}",
                return_code=-1,
                execution_time=execution_time,
                timestamp=datetime.now().isoformat(),
                success=False
            )
    
    async def _execute_local_zsh(self, command: str, timeout: int, output_callback: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
        """Execute command in local zsh shell."""
        import os

        # Get the user's full environment
        env = os.environ.copy()

        process = await asyncio.create_subprocess_shell(
            command,
            shell=True,
            executable='/bin/zsh',
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
        )

        try:
            if output_callback:
                # Stream output with callback
                stdout, stderr = await self._stream_output(process, timeout, output_callback)
            else:
                # Regular execution
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )

            return {
                'stdout': stdout.decode('utf-8', errors='replace') if isinstance(stdout, bytes) else stdout,
                'stderr': stderr.decode('utf-8', errors='replace') if isinstance(stderr, bytes) else stderr,
                'return_code': process.returncode
            }
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise
    
    async def _execute_blackarch_bash(self, command: str, timeout: int, output_callback: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
        """Execute command in BlackArch Docker container."""
        import os
        import shutil
        container_name = self.settings.docker.container_name

        # Find docker executable - try common locations
        docker_path = shutil.which('docker')
        if not docker_path:
            # Try common locations if which fails
            for path in ['/usr/bin/docker', '/usr/local/bin/docker', '/bin/docker']:
                if os.path.exists(path):
                    docker_path = path
                    break

        if not docker_path:
            docker_path = 'docker'  # Fallback to hoping it's in PATH

        # Escape the command properly for nested shell execution
        escaped_command = command.replace('\\', '\\\\').replace('"', '\\"').replace('$', '\\$').replace('`', '\\`')

        # Build docker exec command with full path
        docker_command = f'{docker_path} exec {container_name} bash -c "{escaped_command}"'

        process = await asyncio.create_subprocess_shell(
            docker_command,
            shell=True,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        try:
            if output_callback:
                # Stream output with callback
                stdout, stderr = await self._stream_output(process, timeout, output_callback)
            else:
                # Regular execution
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )

            return {
                'stdout': stdout.decode('utf-8', errors='replace') if isinstance(stdout, bytes) else stdout,
                'stderr': stderr.decode('utf-8', errors='replace') if isinstance(stderr, bytes) else stderr,
                'return_code': process.returncode
            }
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise
    
    async def _execute_system(self, command: str, timeout: int, output_callback: Optional[Callable[[str], None]] = None) -> Dict[str, Any]:
        """
        Execute system command (placeholder for system interface commands).
        This is for special system operations that don't fit shell execution.
        """
        # For now, treat system commands as local shell commands
        # This can be extended for special system operations
        return await self._execute_local_zsh(command, timeout, output_callback)

    async def _stream_output(self, process: asyncio.subprocess.Process, timeout: int, output_callback: Callable[[str], None]) -> tuple[str, str]:
        """
        Stream output from a process and call callback with new lines.

        Args:
            process: The subprocess to read from
            timeout: Timeout in seconds
            output_callback: Callback to call with each new line

        Returns:
            Tuple of (stdout, stderr) as strings
        """
        stdout_lines = []
        stderr_lines = []

        async def read_stream(stream, lines_list, is_stderr=False):
            """Read from a stream line by line."""
            while True:
                try:
                    line = await stream.readline()
                    if not line:
                        break

                    decoded_line = line.decode('utf-8', errors='replace').rstrip()
                    lines_list.append(decoded_line)

                    # Call callback with new line (only for stdout)
                    if not is_stderr and output_callback:
                        output_callback(decoded_line)

                except Exception:
                    break

        try:
            # Read both streams concurrently with timeout
            await asyncio.wait_for(
                asyncio.gather(
                    read_stream(process.stdout, stdout_lines, False),
                    read_stream(process.stderr, stderr_lines, True)
                ),
                timeout=timeout
            )

            # Wait for process to complete
            await process.wait()

        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise

        return '\n'.join(stdout_lines), '\n'.join(stderr_lines)
    
    async def execute_multiple_commands(
        self,
        commands: list,
        target: SendToTarget,
        timeout: Optional[int] = None
    ) -> list[TerminalResult]:
        """
        Execute multiple commands in parallel.
        
        Args:
            commands: List of command strings
            target: Execution target
            timeout: Optional timeout per command
            
        Returns:
            List of TerminalResult objects
        """
        tasks = [
            self.execute_command(cmd, target, timeout)
            for cmd in commands
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to error results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(TerminalResult(
                    terminal_id=str(uuid.uuid4()),
                    command=commands[i],
                    stdout="",
                    stderr=f"Exception: {str(result)}",
                    return_code=-1,
                    execution_time=0.0,
                    timestamp=datetime.now().isoformat(),
                    success=False
                ))
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_result(self, terminal_id: str) -> Optional[TerminalResult]:
        """Get result by terminal ID."""
        return self.results.get(terminal_id)
    
    def clear_results(self):
        """Clear all stored results."""
        self.results.clear()

