"""BlackArch Linux tools utilities."""

import subprocess
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ToolInfo:
    """Information about a BlackArch tool."""
    name: str
    category: str
    description: str = ""


class BlackArchTools:
    """Utilities for interacting with BlackArch Linux tools."""
    
    @staticmethod
    def list_categories(container_name: str = "blackarch-full") -> List[str]:
        """
        List all BlackArch tool categories.
        
        Args:
            container_name: Name of the BlackArch Docker container
            
        Returns:
            List of category names
        """
        try:
            result = subprocess.run(
                ["docker", "exec", container_name, "bash", "-c", "pacman -Sg | grep blackarch"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                categories = [line.strip() for line in result.stdout.split('\n') if line.strip()]
                return categories
            else:
                return []
                
        except Exception as e:
            print(f"Error listing categories: {e}")
            return []
    
    @staticmethod
    def list_tools_in_category(category: str, container_name: str = "blackarch-full") -> List[str]:
        """
        List all tools in a specific BlackArch category.
        
        Args:
            category: Category name (e.g., 'blackarch-scanner')
            container_name: Name of the BlackArch Docker container
            
        Returns:
            List of tool names
        """
        try:
            result = subprocess.run(
                ["docker", "exec", container_name, "bash", "-c", f"pacman -Qg {category}"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                # Output format: "category toolname"
                tools = []
                for line in result.stdout.split('\n'):
                    if line.strip():
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            tools.append(parts[1])
                return tools
            else:
                return []
                
        except Exception as e:
            print(f"Error listing tools in category {category}: {e}")
            return []
    
    @staticmethod
    def search_tools(query: str, container_name: str = "blackarch-full") -> List[ToolInfo]:
        """
        Search for tools matching a query.
        
        Args:
            query: Search query
            container_name: Name of the BlackArch Docker container
            
        Returns:
            List of matching tools with information
        """
        try:
            result = subprocess.run(
                ["docker", "exec", container_name, "bash", "-c", f"pacman -Ss {query}"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            tools = []
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                i = 0
                while i < len(lines):
                    line = lines[i].strip()
                    if line and '/' in line:
                        # Parse tool name and category
                        parts = line.split('/')
                        if len(parts) >= 2:
                            category = parts[0].strip()
                            name_version = parts[1].split()
                            if name_version:
                                name = name_version[0].strip()
                                # Next line usually contains description
                                description = ""
                                if i + 1 < len(lines):
                                    description = lines[i + 1].strip()
                                
                                tools.append(ToolInfo(
                                    name=name,
                                    category=category,
                                    description=description
                                ))
                    i += 1
            
            return tools
            
        except Exception as e:
            print(f"Error searching tools: {e}")
            return []
    
    @staticmethod
    def get_tool_info(tool_name: str, container_name: str = "blackarch-full") -> Optional[ToolInfo]:
        """
        Get information about a specific tool.
        
        Args:
            tool_name: Name of the tool
            container_name: Name of the BlackArch Docker container
            
        Returns:
            Tool information or None if not found
        """
        tools = BlackArchTools.search_tools(tool_name, container_name)
        for tool in tools:
            if tool.name == tool_name:
                return tool
        return None
    
    @staticmethod
    def recommend_tools_for_target(target_type: str) -> Dict[str, List[str]]:
        """
        Recommend tool categories based on target type.
        
        Args:
            target_type: Type of target ('website', 'person', 'file')
            
        Returns:
            Dictionary mapping categories to recommended tools
        """
        recommendations = {
            'website': {
                'blackarch-scanner': ['nmap', 'nikto', 'whatweb'],
                'blackarch-webapp': ['sqlmap', 'wpscan', 'dirb', 'gobuster'],
                'blackarch-recon': ['theharvester', 'sublist3r', 'amass'],
                'blackarch-fuzzer': ['wfuzz', 'ffuf'],
            },
            'person': {
                'blackarch-recon': ['theharvester', 'sherlock', 'maltego'],
                'blackarch-social': ['set', 'king-phisher'],
                'blackarch-forensic': ['exiftool', 'metagoofil'],
            },
            'file': {
                'blackarch-forensic': ['binwalk', 'foremost', 'volatility'],
                'blackarch-reversing': ['radare2', 'ghidra', 'strings'],
                'blackarch-malware': ['yara', 'clamav'],
                'blackarch-crypto': ['hashcat', 'john'],
            }
        }
        
        return recommendations.get(target_type.lower(), {})

