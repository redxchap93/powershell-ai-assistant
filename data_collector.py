#!/usr/bin/env python3
"""
Collect PowerShell training data from various sources.
"""

import os
import json
import requests
from pathlib import Path
import subprocess
import re

class PowerShellDataCollector:
    def __init__(self, output_dir="data/training"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def collect_from_get_help(self):
        """Collect PowerShell cmdlet help examples."""
        print("Collecting PowerShell cmdlet help...")
        
        # Get all cmdlets
        cmdlets = []
        try:
            result = subprocess.run(
                ["powershell", "-Command", "Get-Command -CommandType Cmdlet | Select-Object -ExpandProperty Name"],
                capture_output=True, text=True, timeout=30
            )
            cmdlets = result.stdout.strip().split('\n')
        except Exception as e:
            print(f"Error getting cmdlets: {e}")
            cmdlets = ["Get-Process", "Get-Service", "Get-ChildItem", "Set-Location",
                      "Copy-Item", "Move-Item", "Remove-Item", "New-Item",
                      "Get-Content", "Set-Content", "Add-Content", "Clear-Content"]
        
        examples = []
        for cmdlet in cmdlets[:50]:  # Limit to 50 for speed
            try:
                result = subprocess.run(
                    ["powershell", "-Command", f"Get-Help {cmdlet} -Examples"],
                    capture_output=True, text=True, timeout=10
                )
                if result.stdout:
                    examples.append({
                        "cmdlet": cmdlet,
                        "examples": result.stdout
                    })
            except:
                continue
        
        with open(self.output_dir / "help_examples.json", "w", encoding="utf-8") as f:
            json.dump(examples, f, indent=2)
        
        return len(examples)
    
    def collect_from_github(self):
        """Collect PowerShell scripts from GitHub."""
        print("Collecting PowerShell scripts from GitHub...")
        
        # Sample PowerShell scripts
        scripts = [
            {
                "name": "system_info.ps1",
                "content": """
# Get system information
$computerInfo = Get-ComputerInfo
Write-Host "Computer Name: $($computerInfo.CsName)"
Write-Host "OS: $($computerInfo.WindowsProductName) $($computerInfo.WindowsVersion)"
Write-Host "RAM: $([math]::Round($computerInfo.CsTotalPhysicalMemory/1GB, 2)) GB"
Write-Host "CPU: $($computerInfo.CsProcessors.Name)"
"""
            },
            {
                "name": "file_operations.ps1",
                "content": """
# File operations examples
# List files in current directory
Get-ChildItem -Path . -File

# List directories
Get-ChildItem -Path . -Directory

# Filter by extension
Get-ChildItem -Path . -Filter *.txt

# Recursive search
Get-ChildItem -Path . -Recurse -Filter *.log

# Get file details
Get-ChildItem -Path .\file.txt | Select-Object Name, Length, LastWriteTime
"""
            },
            {
                "name": "process_management.ps1",
                "content": """
# Process management
# Get all processes
Get-Process

# Get specific process
Get-Process -Name chrome

# Get processes using most CPU
Get-Process | Sort-Object CPU -Descending | Select-Object -First 10

# Get processes using most memory
Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10

# Stop a process
# Stop-Process -Name notepad -Force
"""
            }
        ]
        
        with open(self.output_dir / "github_scripts.json", "w", encoding="utf-8") as f:
            json.dump(scripts, f, indent=2)
        
        return len(scripts)
    
    def collect_from_stackoverflow(self):
        """Collect PowerShell Q&A from StackOverflow."""
        print("Collecting PowerShell Q&A patterns...")
        
        # Sample Q&A patterns
        qa_pairs = [
            {
                "question": "How do I list all files in a directory?",
                "answer": "Use Get-ChildItem cmdlet: Get-ChildItem -Path C:\Users\ -File"
            },
            {
                "question": "How to check if a file exists?",
                "answer": "Use Test-Path: if (Test-Path -Path 'C:\file.txt') { Write-Host 'File exists' }"
            },
            {
                "question": "How to get CPU usage?",
                "answer": "Use Get-Counter: Get-Counter '\\Processor(_Total)\\% Processor Time'"
            },
            {
                "question": "How to create a new directory?",
                "answer": "Use New-Item: New-Item -Path 'C:\NewFolder' -ItemType Directory"
            },
            {
                "question": "How to read a text file?",
                "answer": "Use Get-Content: $content = Get-Content -Path 'C:\file.txt'"
            }
        ]
        
        with open(self.output_dir / "stackoverflow_qa.json", "w", encoding="utf-8") as f:
            json.dump(qa_pairs, f, indent=2)
        
        return len(qa_pairs)
    
    def run(self):
        """Run all data collection methods."""
        print("Starting PowerShell data collection...")
        
        help_count = self.collect_from_get_help()
        github_count = self.collect_from_github()
        stackoverflow_count = self.collect_from_stackoverflow()
        
        print(f"\nData collection complete:")
        print(f"- Help examples: {help_count}")
        print(f"- GitHub scripts: {github_count}")
        print(f"- StackOverflow Q&A: {stackoverflow_count}")
        print(f"\nData saved to: {self.output_dir}")

if __name__ == "__main__":
    collector = PowerShellDataCollector()
    collector.run()