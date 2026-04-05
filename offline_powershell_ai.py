#!/usr/bin/env python3
"""
Self-Sufficient Offline PowerShell AI Model
Specialized for PowerShell only, works completely offline
"""

import os
import sys
import json
import pickle
import re
import sqlite3
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import hashlib
from datetime import datetime

# Local knowledge base for PowerShell
POWERSHELL_KNOWLEDGE = {
    "cmdlets": {
        "Get-ChildItem": "Lists items in a directory",
        "Get-Process": "Gets running processes",
        "Get-Service": "Gets services",
        "Get-Content": "Gets file content",
        "Set-Content": "Sets file content",
        "New-Item": "Creates new items",
        "Remove-Item": "Removes items",
        "Copy-Item": "Copies items",
        "Move-Item": "Moves items",
        "Rename-Item": "Renames items",
        "Invoke-WebRequest": "Downloads content from web",
        "Invoke-Expression": "Runs PowerShell expression",
        "Select-Object": "Selects object properties",
        "Where-Object": "Filters objects",
        "ForEach-Object": "Processes each object",
        "Sort-Object": "Sorts objects",
        "Group-Object": "Groups objects",
        "Measure-Object": "Measures object properties",
        "Export-Csv": "Exports to CSV",
        "Import-Csv": "Imports from CSV",
        "ConvertTo-Json": "Converts to JSON",
        "ConvertFrom-Json": "Converts from JSON",
        "Get-Date": "Gets current date/time",
        "Get-Random": "Gets random number",
        "Get-Help": "Gets help",
        "Get-Command": "Gets commands",
        "Get-Member": "Gets object members",
    },
    "operators": {
        "|": "Pipeline operator",
        ">": "Redirect output to file",
        ">>": "Append output to file",
        "$": "Variable prefix",
        "@": "Array/hashtable prefix",
        "-eq": "Equals",
        "-ne": "Not equals",
        "-lt": "Less than",
        "-le": "Less than or equal",
        "-gt": "Greater than",
        "-ge": "Greater than or equal",
        "-like": "Like (wildcard)",
        "-notlike": "Not like",
        "-match": "Regex match",
        "-notmatch": "Not regex match",
        "-contains": "Contains",
        "-notcontains": "Not contains",
        "-in": "In array",
        "-notin": "Not in array",
        "-and": "Logical AND",
        "-or": "Logical OR",
        "-not": "Logical NOT",
        "!": "Logical NOT",
    },
    "common_patterns": {
        "list_files": "Get-ChildItem -Path . -File",
        "list_dirs": "Get-ChildItem -Path . -Directory",
        "find_file": "Get-ChildItem -Path . -Recurse -Filter '*.txt' -File",
        "process_by_cpu": "Get-Process | Sort-Object CPU -Descending | Select-Object -First 10",
        "service_status": "Get-Service | Where-Object {$_.Status -eq 'Running'}",
        "read_lines": "Get-Content -Path 'file.txt' | ForEach-Object { $_.Trim() }",
        "count_lines": "(Get-Content -Path 'file.txt').Count",
        "file_size": "Get-ChildItem -Path 'file.txt' | Select-Object Name, Length",
        "disk_space": "Get-PSDrive | Where-Object {$_.Free} | Select-Object Name, Used, Free",
        "system_info": "Get-ComputerInfo",
        "network_info": "Get-NetIPConfiguration",
        "create_dir": "New-Item -Path 'C:\\NewFolder' -ItemType Directory",
        "delete_file": "Remove-Item -Path 'C:\\file.txt' -Force",
        "copy_files": "Copy-Item -Path 'C:\\source\\*' -Destination 'C:\\destination' -Recurse",
        "rename_file": "Rename-Item -Path 'C:\\old.txt' -NewName 'new.txt'",
        "download_file": "Invoke-WebRequest -Uri 'https://example.com/file.txt' -OutFile 'file.txt'",
        "json_parse": "$json = Get-Content -Path 'data.json' | ConvertFrom-Json",
        "csv_export": "Get-Process | Export-Csv -Path 'processes.csv' -NoTypeInformation",
        "if_statement": "if ($condition) { # code } else { # code }",
        "for_loop": "for ($i=0; $i -lt 10; $i++) { Write-Host $i }",
        "foreach_loop": "foreach ($item in $collection) { Write-Host $item }",
        "while_loop": "while ($condition) { # code }",
        "do_while": "do { # code } while ($condition)",
        "function_def": "function MyFunction { param($Param1) # code return $result }",
    },
    "error_fixes": {
        "missing_dollar": "Add $ before variable names",
        "missing_quotes": "Wrap strings in quotes",
        "pipe_spacing": "Add spaces around pipe operator |",
        "parameter_spacing": "Add space after dash in parameters",
        "missing_braces": "Ensure { and } are properly paired",
        "semicolon_issue": "Remove ; at end of lines (not needed in PowerShell)",
        "case_sensitive": "PowerShell is case-insensitive for cmdlets",
        "path_issues": "Use proper path separators (\\ for Windows)",
        "escape_chars": "Use backtick ` for escaping",
        "array_syntax": "Use @() for arrays, not []",
    }
}

class PowerShellKnowledgeBase:
    """Local knowledge base for PowerShell AI"""
    
    def __init__(self, db_path: str = "powershell_knowledge.db"):
        self.db_path = Path(db_path)
        self.init_database()
        
    def init_database(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cmdlets (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE,
                description TEXT,
                syntax TEXT,
                examples TEXT,
                category TEXT,
                usage_count INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY,
                pattern_name TEXT UNIQUE,
                pattern_code TEXT,
                description TEXT,
                usage_count INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_queries (
                id INTEGER PRIMARY KEY,
                query TEXT,
                response TEXT,
                success BOOLEAN,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS error_fixes (
                id INTEGER PRIMARY KEY,
                error_pattern TEXT,
                fix TEXT,
                examples TEXT,
                usage_count INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Populate with initial data
        self.populate_initial_data()
    
    def populate_initial_data(self):
        """Populate database with PowerShell knowledge"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insert cmdlets
        for cmdlet, desc in POWERSHELL_KNOWLEDGE["cmdlets"].items():
            cursor.execute('''
                INSERT OR IGNORE INTO cmdlets (name, description) 
                VALUES (?, ?)
            ''', (cmdlet, desc))
        
        # Insert patterns
        for pattern_name, pattern_code in POWERSHELL_KNOWLEDGE["common_patterns"].items():
            cursor.execute('''
                INSERT OR IGNORE INTO patterns (pattern_name, pattern_code) 
                VALUES (?, ?)
            ''', (pattern_name, pattern_code))
        
        # Insert error fixes
        for error, fix in POWERSHELL_KNOWLEDGE["error_fixes"].items():
            cursor.execute('''
                INSERT OR IGNORE INTO error_fixes (error_pattern, fix) 
                VALUES (?, ?)
            ''', (error, fix))
        
        conn.commit()
        conn.close()
        
    def search_cmdlet(self, query: str) -> List[Dict]:
        """Search for cmdlets"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM cmdlets 
            WHERE name LIKE ? OR description LIKE ?
            ORDER BY usage_count DESC
            LIMIT 10
        ''', (f'%{query}%', f'%{query}%'))
        
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results
    
    def get_pattern(self, pattern_name: str) -> Optional[Dict]:
        """Get a specific pattern"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM patterns WHERE pattern_name = ?', (pattern_name,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def log_query(self, query: str, response: str, success: bool = True):
        """Log user query for learning"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_queries (query, response, success)
            VALUES (?, ?, ?)
        ''', (query, response, success))
        
        conn.commit()
        conn.close()

class PowerShellAIModel:
    """Core PowerShell AI model"""
    
    def __init__(self):
        self.knowledge_base = PowerShellKnowledgeBase()
        self.pattern_cache = {}
        
    def understand_request(self, request: str) -> Dict:
        """Understand what the user wants"""
        request_lower = request.lower()
        
        # Determine request type
        request_type = "unknown"
        
        if any(word in request_lower for word in ["how", "how to", "how do i", "how can i"]):
            request_type = "how_to"
        elif any(word in request_lower for word in ["what", "what is", "what does", "explain"]):
            request_type = "explanation"
        elif any(word in request_lower for word in ["fix", "error", "problem", "issue", "not working"]):
            request_type = "fix_error"
        elif any(word in request_lower for word in ["create", "make", "build", "generate", "write"]):
            request_type = "create_code"
        elif any(word in request_lower for word in ["list", "show", "get", "find", "search"]):
            request_type = "retrieve_info"
        elif any(word in request_lower for word in ["convert", "transform", "change", "modify"]):
            request_type = "transform_code"
        
        # Extract key terms
        key_terms = []
        for term in POWERSHELL_KNOWLEDGE["cmdlets"].keys():
            if term.lower() in request_lower:
                key_terms.append(term)
        
        for term in POWERSHELL_KNOWLEDGE["common_patterns"].keys():
            if term in request_lower:
                key_terms.append(term)
        
        return {
            "type": request_type,
            "key_terms": key_terms,
            "original": request
        }
    
    def generate_response(self, request: str) -> str:
        """Generate PowerShell code or explanation"""
        analysis = self.understand_request(request)
        
        if analysis["type"] == "how_to":
            return self.generate_how_to(request, analysis)
        elif analysis["type"] == "explanation":
            return self.generate_explanation(request, analysis)
        elif analysis["type"] == "fix_error":
            return self.generate_fix(request, analysis)
        elif analysis["type"] == "create_code":
            return self.generate_code(request, analysis)
        elif analysis["type"] == "retrieve_info":
            return self.generate_retrieval(request, analysis)
        elif analysis["type"] == "transform_code":
            return self.generate_transform(request, analysis)
        else:
            return self.generate_general_response(request, analysis)
    
    def generate_how_to(self, request: str, analysis: Dict) -> str:
        """Generate how-to instructions"""
        request_lower = request.lower()
        
        # Check for common patterns
        for pattern_name, pattern_code in POWERSHELL_KNOWLEDGE["common_patterns"].items():
            if pattern_name in request_lower:
                pattern = self.knowledge_base.get_pattern(pattern_name)
                if pattern:
                    response = f"Here's how to {pattern_name.replace('_', ' ')}:\n\n"
                    response += f"```powershell\n{pattern['pattern_code']}\n```\n\n"
                    response += f"This pattern {pattern.get('description', 'is commonly used for this task')}."
                    return response
        
        # Check for cmdlets
        cmdlet_results = self.knowledge_base.search_cmdlet(request)
        if cmdlet_results:
            cmdlet = cmdlet_results[0]
            response = f"Here's how to use {cmdlet['name']}:\n\n"
            response += f"**Description:** {cmdlet['description']}\n\n"
            response += "**Basic syntax:**\n```powershell\n"
            response += f"{cmdlet['name']} [-Parameter Value]\n```\n\n"
            response += "**Common usage:**\n```powershell\n"
            # Generate example based on cmdlet name
            if "Get-ChildItem" in cmdlet['name']:
                response += "Get-ChildItem -Path C:\\ -File -Recurse\n"
                response += "Get-ChildItem -Path . -Directory\n"
            elif "Get-Process" in cmdlet['name']:
                response += "Get-Process -Name chrome\n"
                response += "Get-Process | Sort-Object CPU -Descending\n"
            elif "Get-Service" in cmdlet['name']:
                response += "Get-Service -Name WinRM\n"
                response += "Get-Service | Where-Object {$_.Status -eq 'Running'}\n"
            else:
                response += f"# Example usage of {cmdlet['name']}\n"
                response += f"{cmdlet['name']} -Parameter Example\n"
            response += "```"
            return response
        
        # Generic how-to
        return f"To accomplish this in PowerShell:\n\n1. Identify the appropriate cmdlet\n2. Specify parameters as needed\n3. Use pipeline (|) for chaining commands\n4. Consider error handling with -ErrorAction\n\nFor example:\n```powershell\n# Basic pattern\nGet-Command -Name *Item*\n```"
    
    def generate_explanation(self, request: str, analysis: Dict) -> str:
        """Generate explanations"""
        request_lower = request.lower()
        
        # Check for operators
        for operator, desc in POWERSHELL_KNOWLEDGE["operators"].items():
            if operator in request or operator.replace('-', ' ') in request_lower:
                return f"**{operator}** - {desc}\n\nExample:\n```powershell\n# Using {operator}\nGet-Process | Where-Object {{$_.CPU -gt 50}}\n```"
        
        # Check for cmdlets
        for cmdlet, desc in POWERSHELL_KNOWLEDGE["cmdlets"].items():
            if cmdlet.lower() in request_lower:
                return f"**{cmdlet}** - {desc}\n\n**Common parameters:**\n- -Path: Specifies the path\n- -Name: Specifies the name\n- -Value: Specifies the value\n\n**Example:**\n```powershell\n{cmdlet} -Path C:\\Windows\n```"
        
        return "PowerShell is a task automation and configuration management framework from Microsoft, consisting of a command-line shell and scripting language."
    
    def generate_fix(self, request: str, analysis: Dict) -> str:
        """Generate error fixes"""
        # Common error patterns
        error_patterns = {
            r"cannot find.*parameter": "Check parameter spelling and ensure it exists for the cmdlet",
            r"the term .* is not recognized": "Cmdlet might not be installed or spelled incorrectly",
            r"access is denied": "Run PowerShell as Administrator",
            r"cannot index into a null array": "Variable is null, check if it was initialized",
            r"missing .* in .* statement": "Check syntax, ensure proper structure",
            r"unexpected token": "Check for syntax errors like missing quotes or parentheses",
            r"cannot convert": "Check data types and conversion methods",
            r"object reference not set": "Variable is null, add null check",
        }
        
        for pattern, fix in error_patterns.items():
            if re.search(pattern, request, re.IGNORECASE):
                response = f"**Error:** {pattern}\n\n"
                response += f"**Fix:** {fix}\n\n"
                response += "**Example fix:**\n```powershell\n# Before (error)\n# Your code with error\n\n# After (fixed)\n# Corrected code\n```"
                return response
        
        # General error fixing advice
        return "To fix PowerShell errors:\n\n1. Read the error message carefully\n2. Check cmdlet spelling and parameters\n3. Ensure proper syntax (quotes, braces, parentheses)\n4. Check variable names and scope\n5. Use Get-Help for cmdlet documentation\n6. Consider using -ErrorAction SilentlyContinue for non-critical errors"
    
    def generate_code(self, request: str, analysis: Dict) -> str:
        """Generate PowerShell code"""
        request_lower = request.lower()
        
        # Map common requests to patterns
        request_mappings = {
            "list files": "list_files",
            "list directories": "list_dirs",
            "find file": "find_file",
            "check processes": "process_by_cpu",
            "check services": "service_status",
            "read file": "read_lines",
            "count lines": "count_lines",
            "check disk space": "disk_space",
            "system information": "system_info",
            "network information": "network_info",
            "create directory": "create_dir",
            "delete file": "delete_file",
            "copy files": "copy_files",
            "download file": "download_file",
            "parse json": "json_parse",
            "export to csv": "csv_export",
        }
        
        for req_key, pattern_key in request_mappings.items():
            if req_key in request_lower:
                pattern = POWERSHELL_KNOWLEDGE["common_patterns"].get(pattern_key)
                if pattern:
                    return f"Here's the PowerShell code:\n\n```powershell\n{pattern}\n```\n\n**Explanation:**\nThis code {POWERSHELL_KNOWLEDGE['common_patterns'].get(pattern_key, 'performs the requested task')}."
        
        # Generate custom code based on request
        return self.generate_custom_code(request)
    
    def generate_custom_code(self, request: str) -> str:
        """Generate custom PowerShell code based on request"""
        # Simple code generation based on keywords
        keywords = {
            "loop": "for ($i=0; $i -lt 10; $i++) { Write-Host \"Iteration: $i\" }",
            "condition": "if ($value -gt 10) { Write-Host \"Value is greater than 10\" } else { Write-Host \"Value is 10 or less\" }",
            "function": "function MyFunction { param($InputValue) $result = $InputValue * 2 return $result }",
            "array": "$array = @(1, 2, 3, 4, 5)\nforeach ($item in $array) { Write-Host $item }",
            "hashtable": "$hash = @{Name=\"John\"; Age=30; City=\"New York\"}\nWrite-Host $hash.Name",
            "file": "Get-Content -Path \"file.txt\" | ForEach-Object { $_.ToUpper() }",
            "process": "Get-Process | Where-Object {$_.CPU -gt 50} | Select-Object Name, CPU",
            "service": "Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object Name, Status",
        }
        
        code_snippets = []
        for keyword, snippet in keywords.items():
            if keyword in request.lower():
                code_snippets.append(snippet)
        
        if code_snippets:
            code = "\n".join(code_snippets)
            return f"Based on your request, here's some PowerShell code:\n\n```powershell\n{code}\n```"
        
        # Default code template
        return "Here's a template for your PowerShell script:\n\n```powershell\n# PowerShell Script\n# Description: {Add description}\n\n# Parameters\nparam(
    [string]$Parameter1,
    [int]$Parameter2
)\n\n# Main logic\nWrite-Host \"Starting script...\"\n\n# Your code here\n$result = Get-Process | Select-Object -First 5\n\n# Output\n$result | Format-Table -AutoSize\n\nWrite-Host \"Script completed.\"\n```"
    
    def generate_retrieval(self, request: str, analysis: Dict) -> str:
        """Generate information retrieval response"""
        cmdlet_results = self.knowledge_base.search_cmdlet(request)
        
        if cmdlet_results:
            response = "**Relevant PowerShell cmdlets:**\n\n"
            for cmdlet in cmdlet_results[:5]:
                response += f"- **{cmdlet['name']}**: {cmdlet['description']}\n"
            return response
        
        return "Use Get-Command to find available cmdlets:\n\n```powershell\nGet-Command -Noun *Item*\nGet-Command -Verb Get\nGet-Command -Module *\n```"
    
    def generate_transform(self, request: str, analysis: Dict) -> str:
        """Generate code transformation"""
        # Simple transformations
        if "bash" in request.lower() or "shell" in request.lower():
            return "**Bash to PowerShell conversion:**\n\n```bash\n# Bash\nls -la\nfind . -name \"*.txt\"\ngrep \"pattern\" file.txt\n```\n\n```powershell\n# PowerShell equivalent\nGet-ChildItem -Force\nGet-ChildItem -Recurse -Filter \"*.txt\"\nSelect-String -Pattern \"pattern\" -Path file.txt\n```"
        
        return "For code transformation, specify what you want to convert from/to. Common conversions:\n- Bash to PowerShell\n- CMD to PowerShell\n- Python to PowerShell (where applicable)\n- JSON to PowerShell objects"
    
    def generate_general_response(self, request: str, analysis: Dict) -> str:
        """Generate general response"""
        return f"I understand you're asking about PowerShell. Here's what I can help with:\n\n1. **Code generation**: I can write PowerShell scripts for various tasks\n2. **Error fixing**: I can help debug and fix PowerShell errors\n3. **Explanations**: I can explain PowerShell concepts and cmdlets\n4. **Best practices**: I can suggest PowerShell best practices\n\nTry being more specific, like:\n- \"How do I list all files in a directory?\"\n- \"Fix this PowerShell error: ...\"\n- \"Explain what Get-ChildItem does\""

class PowerShellAIInterface:
    """User interface for PowerShell AI"""
    
    def __init__(self):
        self.ai_model = PowerShellAIModel()
        
    def run_interactive(self):
        """Run interactive session"""
        print("=" * 60)
        print("PowerShell AI Assistant (Offline Mode)")
        print("Specialized for PowerShell commands and scripting")
        print("Type 'exit' to quit, 'help' for commands")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\nPS AI> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "q"]:
                    print("Goodbye!")
                    break
                
                elif user_input.lower() in ["help", "?"]:
                    self.show_help()
                    continue
                
                elif user_input.lower() == "clear":
                    os.system("cls" if os.name == "nt" else "clear")
                    continue
                
                # Process the request
                response = self.ai_model.generate_response(user_input)
                
                # Log the query
                self.ai_model.knowledge_base.log_query(user_input, response[:100])
                
                # Display response
                print("\n" + "-" * 60)
                print(response)
                print("-" * 60)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
    
    def show_help(self):
        """Show help information"""
        help_text = """
Available commands:
- Type any PowerShell question or request
- Examples:
  • "How do I list files?"
  • "What does Get-Process do?"
  • "Fix: Get-ChildItem error"
  • "Create a script to find large files"
  • "Convert bash ls to PowerShell"

Special commands:
- help: Show this help
- exit: Exit the assistant
- clear: Clear screen

This AI works completely offline with built-in PowerShell knowledge.
"""
        print(help_text)
    
    def process_single_request(self, request: str):
        """Process a single request and return response"""
        response = self.ai_model.generate_response(request)
        self.ai_model.knowledge_base.log_query(request, response[:100])
        return response

def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Offline PowerShell AI Assistant")
    parser.add_argument("--query", help="Process a single query")
    parser.add_argument("--interactive", action="store_true", help="Start interactive mode")
    
    args = parser.parse_args()
    
    interface = PowerShellAIInterface()
    
    if args.query:
        response = interface.process_single_request(args.query)
        print(response)
    else:
        interface.run_interactive()

if __name__ == "__main__":
    main()