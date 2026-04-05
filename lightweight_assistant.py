#!/usr/bin/env python3
"""
Lightweight PowerShell AI Assistant - No heavy ML dependencies
"""

import json
import re
import random
from typing import List, Dict
import subprocess
import sys

class LightweightPowerShellAI:
    def __init__(self):
        self.command_patterns = self.load_command_patterns()
        self.qa_pairs = self.load_qa_pairs()
        
    def load_command_patterns(self) -> Dict:
        """Load PowerShell command patterns."""
        return {
            # File operations
            "list.*file": "Get-ChildItem -Path . -File",
            "list.*directory": "Get-ChildItem -Path . -Directory",
            "find.*file": "Get-ChildItem -Path . -Recurse -Filter *.txt",
            "create.*folder": "New-Item -Path 'C:\\NewFolder' -ItemType Directory",
            "delete.*file": "Remove-Item -Path 'C:\\file.txt' -Force",
            "copy.*file": "Copy-Item -Path 'C:\\source.txt' -Destination 'C:\\dest.txt'",
            "move.*file": "Move-Item -Path 'C:\\source.txt' -Destination 'C:\\dest.txt'",
            "read.*file": "Get-Content -Path 'C:\\file.txt'",
            "write.*file": "Set-Content -Path 'C:\\file.txt' -Value 'Hello World'",
            
            # System info
            "system.*info": "Get-ComputerInfo",
            "cpu.*usage": "Get-Counter '\\\\Processor(_Total)\\\\% Processor Time'",
            "memory.*usage": "Get-Counter '\\\\Memory\\\\Available MBytes'",
            "disk.*space": "Get-PSDrive | Select-Object Name, Used, Free",
            "network.*info": "Get-NetIPConfiguration",
            "process.*list": "Get-Process | Sort-Object CPU -Descending",
            "service.*list": "Get-Service | Where-Object {$_.Status -eq 'Running'}",
            
            # Common tasks
            "restart.*service": "Restart-Service -Name 'ServiceName'",
            "stop.*process": "Stop-Process -Name 'ProcessName' -Force",
            "check.*update": "Get-WindowsUpdate",
            "install.*package": "Install-Package -Name 'PackageName'",
            "uninstall.*program": "Get-Package -Name 'ProgramName' | Uninstall-Package",
            
            # PowerShell specific
            "get.*help": "Get-Help Get-ChildItem -Examples",
            "list.*cmdlet": "Get-Command -CommandType Cmdlet",
            "list.*function": "Get-Command -CommandType Function",
            "create.*function": "function MyFunction { param($Name) Write-Host \"Hello $Name\" }",
            "create.*script": "New-Item -Path 'C:\\script.ps1' -ItemType File -Value '# PowerShell script'",
        }
    
    def load_qa_pairs(self) -> List[Dict]:
        """Load common Q&A pairs."""
        return [
            {
                "question": "how do i list all files",
                "answer": "Get-ChildItem -Path . -File"
            },
            {
                "question": "how to check if file exists",
                "answer": "Test-Path -Path 'C:\\file.txt'"
            },
            {
                "question": "how to get current directory",
                "answer": "Get-Location"
            },
            {
                "question": "how to change directory",
                "answer": "Set-Location -Path 'C:\\Users'"
            },
            {
                "question": "how to see command history",
                "answer": "Get-History"
            },
            {
                "question": "how to clear screen",
                "answer": "Clear-Host"
            },
            {
                "question": "how to get help",
                "answer": "Get-Help Get-ChildItem -Examples"
            },
            {
                "question": "how to export to csv",
                "answer": "Get-Process | Export-Csv -Path 'processes.csv'"
            },
            {
                "question": "how to import from csv",
                "answer": "$data = Import-Csv -Path 'data.csv'"
            },
            {
                "question": "how to filter results",
                "answer": "Get-Process | Where-Object {$_.CPU -gt 10}"
            },
            {
                "question": "how to sort results",
                "answer": "Get-Process | Sort-Object CPU -Descending"
            },
            {
                "question": "how to select columns",
                "answer": "Get-Process | Select-Object Name, CPU, Memory"
            },
            {
                "question": "how to count items",
                "answer": "(Get-ChildItem).Count"
            },
            {
                "question": "how to loop through files",
                "answer": "Get-ChildItem *.txt | ForEach-Object { Write-Host $_.Name }"
            },
            {
                "question": "how to create variable",
                "answer": "$myVar = 'Hello World'"
            },
            {
                "question": "how to create array",
                "answer": "$myArray = @('item1', 'item2', 'item3')"
            },
            {
                "question": "how to create hashtable",
                "answer": "$myHash = @{Key1='Value1'; Key2='Value2'}"
            },
        ]
    
    def suggest_command(self, description: str) -> str:
        """Suggest PowerShell command based on description."""
        description_lower = description.lower()
        
        # First, check Q&A pairs
        for qa in self.qa_pairs:
            if qa["question"] in description_lower:
                return qa["answer"]
        
        # Then check command patterns
        for pattern, command in self.command_patterns.items():
            if re.search(pattern, description_lower):
                return command
        
        # If no match, generate a generic suggestion
        return self.generate_generic_suggestion(description)
    
    def generate_generic_suggestion(self, description: str) -> str:
        """Generate a generic PowerShell suggestion."""
        words = description.lower().split()
        
        # Common PowerShell cmdlet prefixes
        prefixes = ["Get", "Set", "New", "Remove", "Start", "Stop", "Test", "Import", "Export"]
        
        # Common nouns
        nouns = ["Process", "Service", "Item", "Content", "Object", "Property", "Computer", "System"]
        
        # Try to construct a cmdlet
        for prefix in prefixes:
            for noun in nouns:
                if any(word in noun.lower() for word in words):
                    return f"{prefix}-{noun}"
        
        # Default fallback
        return "Get-Help about_common_parameters"
    
    def fix_syntax(self, code: str) -> str:
        """Fix common PowerShell syntax errors."""
        fixes = [
            # Missing $ for variables
            (r"(\W|^)([a-zA-Z_][a-zA-Z0-9_]*)\s*=", r"\1$\2 ="),
            # Missing quotes for strings
            (r"=\s*([a-zA-Z_][a-zA-Z0-9_]*)(\s|$)", r"= '\1'\2"),
            # Fix pipe spacing
            (r"(\S)\|(\S)", r"\1 | \2"),
            # Fix parameter spacing
            (r"(\S)-(\w+)", r"\1 -$2"),
            # Fix comparison operators
            (r"(\s)==(\s)", r"\1-eq\2"),
            (r"(\s)!=(\s)", r"\1-ne\2"),
            (r"(\s)<(\s)", r"\1-lt\2"),
            (r"(\s)>(\s)", r"\1-gt\2"),
        ]
        
        fixed_code = code
        for pattern, replacement in fixes:
            fixed_code = re.sub(pattern, replacement, fixed_code)
        
        return fixed_code
    
    def get_examples(self, category: str = None) -> List[str]:
        """Get example PowerShell commands."""
        examples = {
            "basic": [
                "Get-ChildItem",
                "Get-Process",
                "Get-Service",
                "Get-Content file.txt",
                "Set-Content file.txt 'Hello'"
            ],
            "system": [
                "Get-ComputerInfo",
                "Get-NetIPConfiguration", 
                "Get-PSDrive",
                "Get-Counter '\\\\Processor(_Total)\\\\% Processor Time'"
            ],
            "files": [
                "New-Item -ItemType Directory -Path 'C:\\NewFolder'",
                "Copy-Item source.txt destination.txt",
                "Remove-Item file.txt -Force",
                "Rename-Item old.txt new.txt"
            ],
            "advanced": [
                "Get-Process | Where-Object {$_.CPU -gt 10} | Sort-Object CPU -Descending",
                "Get-ChildItem -Recurse -Filter *.log | Select-Object Name, Length, LastWriteTime",
                "$services = Get-Service | Where-Object {$_.Status -eq 'Running'}; $services.Count",
                "Get-EventLog -LogName System -Newest 10 | Format-Table -AutoSize"
            ]
        }
        
        if category and category in examples:
            return examples[category]
        else:
            # Return all examples
            all_examples = []
            for cat in examples.values():
                all_examples.extend(cat)
            return all_examples
    
    def interactive_mode(self):
        """Run interactive mode."""
        print("=" * 60)
        print("PowerShell AI Assistant (Lightweight Version)")
        print("=" * 60)
        print("Type 'help' for commands, 'exit' to quit")
        print()
        
        while True:
            try:
                user_input = input("PS AI> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "q"]:
                    print("Goodbye!")
                    break
                
                elif user_input.lower() in ["help", "?"]:
                    self.show_help()
                
                elif user_input.lower().startswith("suggest "):
                    description = user_input[8:].strip()
                    suggestion = self.suggest_command(description)
                    print(f"\nSuggested: {suggestion}")
                
                elif user_input.lower().startswith("fix "):
                    code = user_input[4:].strip()
                    fixed = self.fix_syntax(code)
                    print(f"\nOriginal: {code}")
                    print(f"Fixed:    {fixed}")
                
                elif user_input.lower().startswith("examples"):
                    parts = user_input.split()
                    category = parts[1] if len(parts) > 1 else None
                    examples = self.get_examples(category)
                    print(f"\nExamples ({category or 'all'}):")
                    for i, example in enumerate(examples, 1):
                        print(f"  {i}. {example}")
                
                elif user_input.lower() == "test":
                    self.run_test()
                
                else:
                    # Treat as command suggestion request
                    suggestion = self.suggest_command(user_input)
                    print(f"\nSuggested command: {suggestion}")
                    
            except KeyboardInterrupt:
                print("\nInterrupted")
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def show_help(self):
        """Show help information."""
        print("\nAvailable commands:")
        print("  suggest <description>  - Suggest PowerShell command for a task")
        print("  fix <code>             - Fix PowerShell syntax errors")
        print("  examples [category]    - Show example commands")
        print("  test                   - Run a quick test")
        print("  help                   - Show this help")
        print("  exit                   - Exit the assistant")
        print("\nCategories: basic, system, files, advanced")
    
    def run_test(self):
        """Run a quick test of the assistant."""
        test_cases = [
            "list files",
            "check cpu usage",
            "how to read a file",
            "create folder",
            "system information"
        ]
        
        print("\nRunning tests...")
        for test in test_cases:
            suggestion = self.suggest_command(test)
            print(f"  {test}: {suggestion}")
        
        # Test syntax fixing
        test_code = "myvar=value"
        fixed = self.fix_syntax(test_code)
        print(f"\nSyntax fix test:")
        print(f"  Original: {test_code}")
        print(f"  Fixed:    {fixed}")

def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Lightweight PowerShell AI Assistant")
    parser.add_argument("--suggest", help="Suggest command for a task")
    parser.add_argument("--fix", help="Fix PowerShell syntax")
    parser.add_argument("--examples", nargs="?", const="all", help="Show examples")
    parser.add_argument("--test", action="store_true", help="Run tests")
    
    args = parser.parse_args()
    
    assistant = LightweightPowerShellAI()
    
    if args.suggest:
        suggestion = assistant.suggest_command(args.suggest)
        print(f"Suggested: {suggestion}")
    elif args.fix:
        fixed = assistant.fix_syntax(args.fix)
        print(f"Fixed: {fixed}")
    elif args.examples:
        examples = assistant.get_examples(args.examples if args.examples != "all" else None)
        print("Examples:")
        for i, example in enumerate(examples, 1):
            print(f"  {i}. {example}")
    elif args.test:
        assistant.run_test()
    else:
        assistant.interactive_mode()

if __name__ == "__main__":
    main()