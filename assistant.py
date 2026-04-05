#!/usr/bin/env python3
"""
PowerShell AI Assistant - Interactive command-line interface.
"""

import os
import sys
import torch
import pickle
import json
from pathlib import Path
from typing import List, Dict, Optional
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.syntax import Syntax
import psutil

from train import TinyTransformer, PowerShellDataset

class PowerShellAIAssistant:
    def __init__(self, model_path: str = "models/powershell_ai_model.pt"):
        self.console = Console()
        self.model_path = Path(model_path)
        self.model = None
        self.vocab = None
        self.reverse_vocab = None
        self.device = None
        
        self.load_model()
        
    def load_model(self):
        """Load the trained model and vocabulary."""
        self.console.print("[bold blue]Loading PowerShell AI Assistant...[/bold blue]")
        
        # Check for GPU
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.console.print(f"[green]Using device: {self.device}[/green]")
        
        # Load vocabulary
        vocab_path = self.model_path.parent / "vocab.pkl"
        if vocab_path.exists():
            with open(vocab_path, "rb") as f:
                vocab_data = pickle.load(f)
                self.vocab = vocab_data["vocab"]
                self.reverse_vocab = vocab_data["reverse_vocab"]
            self.console.print(f"[green]Loaded vocabulary ({len(self.vocab)} tokens)[/green]")
        else:
            self.console.print("[yellow]Vocabulary not found, using fallback[/yellow]")
            self.vocab = {"<UNK>": 0}
            self.reverse_vocab = {0: "<UNK>"}
        
        # Load model
        if self.model_path.exists():
            try:
                checkpoint = torch.load(self.model_path, map_location=self.device)
                
                # Get config
                config = checkpoint.get("config", {
                    "vocab_size": 10000,
                    "hidden_size": 256,
                    "num_layers": 4,
                    "num_heads": 4,
                    "max_length": 512
                })
                
                # Initialize model
                self.model = TinyTransformer(
                    vocab_size=config["vocab_size"],
                    hidden_size=config["hidden_size"],
                    num_layers=config["num_layers"],
                    num_heads=config["num_heads"],
                    max_length=config["max_length"]
                ).to(self.device)
                
                # Load weights
                self.model.load_state_dict(checkpoint["model_state_dict"])
                self.model.eval()
                
                self.console.print("[green]✓ Model loaded successfully[/green]")
            except Exception as e:
                self.console.print(f"[red]Error loading model: {e}[/red]")
                self.model = None
        else:
            self.console.print("[yellow]Model not found, running in fallback mode[/yellow]")
            self.model = None
    
    def tokenize(self, text: str) -> List[str]:
        """Simple tokenizer."""
        tokens = []
        current = ""
        
        for char in text:
            if char.isspace():
                if current:
                    tokens.append(current)
                    current = ""
            elif char in "|><$@{}[]()=+-*/\\\"'":
                if current:
                    tokens.append(current)
                tokens.append(char)
                current = ""
            else:
                current += char
        
        if current:
            tokens.append(current)
        
        return tokens
    
    def encode(self, text: str, max_length: int = 512) -> List[int]:
        """Encode text to token IDs."""
        if not self.vocab:
            return [0] * max_length
        
        tokens = self.tokenize(text)
        ids = [self.vocab.get(token, 0) for token in tokens[:max_length]]
        
        if len(ids) < max_length:
            ids += [0] * (max_length - len(ids))
        else:
            ids = ids[:max_length]
        
        return ids
    
    def decode(self, ids: List[int]) -> str:
        """Decode token IDs to text."""
        if not self.reverse_vocab:
            return " ".join(str(id) for id in ids)
        
        tokens = [self.reverse_vocab.get(id, "<UNK>") for id in ids if id != 0]
        return " ".join(tokens)
    
    def generate_completion(self, prompt: str, max_tokens: int = 50) -> str:
        """Generate PowerShell code completion."""
        if self.model is None:
            return self.fallback_completion(prompt)
        
        try:
            with torch.no_grad():
                # Encode prompt
                input_ids = self.encode(prompt)
                input_tensor = torch.tensor([input_ids], device=self.device)
                
                # Generate tokens
                generated_ids = input_tensor.tolist()[0]
                
                for _ in range(max_tokens):
                    # Forward pass
                    logits = self.model(input_tensor)
                    
                    # Get next token
                    next_token_logits = logits[0, -1, :]
                    next_token = torch.argmax(next_token_logits).item()
                    
                    # Add to sequence
                    generated_ids.append(next_token)
                    
                    # Update input for next iteration
                    input_tensor = torch.tensor([generated_ids[-512:]], device=self.device)
                    
                    # Stop if we generate end token or reach max length
                    if next_token == 0 or len(generated_ids) >= 512:
                        break
                
                # Decode
                completion = self.decode(generated_ids[len(input_ids):])
                return completion
                
        except Exception as e:
            self.console.print(f"[red]Generation error: {e}[/red]")
            return self.fallback_completion(prompt)
    
    def fallback_completion(self, prompt: str) -> str:
        """Fallback completion using rule-based patterns."""
        prompt_lower = prompt.lower()
        
        # Common PowerShell patterns
        patterns = {
            "get-childitem": "-Path . -File",
            "get-process": "| Sort-Object CPU -Descending",
            "get-service": "| Where-Object {$_.Status -eq 'Running'}",
            "select-object": "-Property Name, Length",
            "where-object": "{$_.Length -gt 100KB}",
            "foreach-object": "{$_.Name}",
            "if": "(condition) { # code } else { # code }",
            "for": "($i=0; $i -lt 10; $i++) { # code }"
        }
        
        for pattern, completion in patterns.items():
            if pattern in prompt_lower:
                return completion
        
        # Default completion
        return "# Add your PowerShell code here"
    
    def suggest_command(self, description: str) -> str:
        """Suggest a PowerShell command based on description."""
        common_commands = {
            "list files": "Get-ChildItem -Path . -File",
            "list directories": "Get-ChildItem -Path . -Directory",
            "check process": "Get-Process -Name",
            "check service": "Get-Service -Name",
            "create directory": "New-Item -Path 'C:\\NewFolder' -ItemType Directory",
            "delete file": "Remove-Item -Path 'C:\\file.txt' -Force",
            "read file": "Get-Content -Path 'C:\\file.txt'",
            "write file": "Set-Content -Path 'C:\\file.txt' -Value 'Hello World'",
            "system info": "Get-ComputerInfo",
            "network info": "Get-NetIPConfiguration",
            "disk space": "Get-PSDrive | Select-Object Name, Used, Free",
            "cpu usage": "Get-Counter '\\\\Processor(_Total)\\\\% Processor Time'",
            "memory usage": "Get-Counter '\\\\Memory\\\\Available MBytes'"
        }
        
        description_lower = description.lower()
        for key, command in common_commands.items():
            if key in description_lower:
                return command
        
        # Try to generate with model
        if self.model:
            completion = self.generate_completion(description, max_tokens=30)
            return completion
        
        return "Get-Help about_common_parameters"
    
    def fix_syntax(self, code: str) -> str:
        """Attempt to fix PowerShell syntax errors."""
        # Common syntax fixes
        fixes = [
            # Missing $ for variables
            (r"(\W|^)([a-zA-Z_][a-zA-Z0-9_]*)\s*=", r"\1$\2 ="),
            # Missing quotes for strings
            (r"=\s*([a-zA-Z_][a-zA-Z0-9_]*)(\s|$)", r"= '\1'\2"),
            # Fix pipe spacing
            (r"(\S)\|(\S)", r"\1 | \2"),
            # Fix parameter spacing
            (r"(\S)-(\w+)", r"\1 -$2"),
        ]
        
        fixed_code = code
        for pattern, replacement in fixes:
            import re
            fixed_code = re.sub(pattern, replacement, fixed_code)
        
        return fixed_code
    
    def get_system_context(self) -> Dict:
        """Get current system context for better suggestions."""
        context = {
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_usage": psutil.disk_usage("C:").percent,
            "process_count": len(psutil.pids()),
            "platform": sys.platform
        }
        return context
    
    def interactive_session(self):
        """Start interactive PowerShell AI session."""
        self.console.print(Panel.fit(
            "[bold cyan]PowerShell AI Assistant[/bold cyan]\\n"
            "[italic]Specialized model for PowerShell commands and syntax[/italic]",
            border_style="cyan"
        ))
        
        self.console.print("[dim]Type 'help' for commands, 'exit' to quit[/dim]")
        
        while True:
            try:
                user_input = Prompt.ask("\\n[bold green]PS AI>[/bold green]").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["exit", "quit", "q"]:
                    self.console.print("[yellow]Goodbye![/yellow]")
                    break
                
                elif user_input.lower() in ["help", "?"]:
                    self.show_help()
                
                elif user_input.lower().startswith("suggest "):
                    description = user_input[8:].strip()
                    suggestion = self.suggest_command(description)
                    self.show_suggestion(description, suggestion)
                
                elif user_input.lower().startswith("complete "):
                    prompt = user_input[9:].strip()
                    completion = self.generate_completion(prompt)
                    self.show_completion(prompt, completion)
                
                elif user_input.lower().startswith("fix "):
                    code = user_input[4:].strip()
                    fixed = self.fix_syntax(code)
                    self.show_fix(code, fixed)
                
                elif user_input.lower() == "context":
                    context = self.get_system_context()
                    self.show_context(context)
                
                elif user_input.lower() == "model":
                    self.show_model_info()
                
                else:
                    # Treat as PowerShell command suggestion request
                    suggestion = self.suggest_command(user_input)
                    self.show_suggestion(user_input, suggestion)
                    
            except KeyboardInterrupt:
                self.console.print("\\n[yellow]Interrupted[/yellow]")
                break
            except Exception as e:
                self.console.print(f"[red]Error: {e}[/red]")
    
    def show_help(self):
        """Show help menu."""
        table = Table(title="Available Commands", show_header=True, header_style="bold magenta")
        table.add_column("Command", style="cyan")
        table.add_column("Description", style="white")
        
        commands = [
            ("suggest <description>", "Suggest PowerShell command for a task"),
            ("complete <partial>", "Complete partial PowerShell command"),
            ("fix <code>", "Fix PowerShell syntax errors"),
            ("context", "Show system context for better suggestions"),
            ("model", "Show model information"),
            ("help", "Show this help"),
            ("exit", "Exit the assistant")
        ]
        
        for cmd, desc in commands:
            table.add_row(cmd, desc)
        
        self.console.print(table)
    
    def show_suggestion(self, description: str, suggestion: str):
        """Display command suggestion."""
        self.console.print(Panel.fit(
            f"[bold]Task:[/bold] {description}\\n\\n"
            f"[bold green]Suggested Command:[/bold green]\\n"
            f"[cyan]{suggestion}[/cyan]",
            title="Command Suggestion",
            border_style="green"
        ))
        
        # Show usage example
        self.console.print("[dim]Example usage:[/dim]")
        example_syntax = Syntax(suggestion, "powershell", theme="monokai")
        self.console.print(example_syntax)
    
    def show_completion(self, prompt: str, completion: str):
        """Display command completion."""
        full_command = prompt + " " + completion
        
        self.console.print(Panel.fit(
            f"[bold]Prompt:[/bold] {prompt}\\n\\n"
            f"[bold green]Completion:[/bold green]\\n"
            f"[cyan]{full_command}[/cyan]",
            title="Command Completion",
            border_style="blue"
        ))
    
    def show_fix(self, original: str, fixed: str):
        """Display syntax fix."""
        self.console.print(Panel.fit(
            f"[bold red]Original:[/bold red]\\n{original}\\n\\n"
            f"[bold green]Fixed:[/bold green]\\n{fixed}",
            title="Syntax Fix",
            border_style="yellow"
        ))
    
    def show_context(self, context: Dict):
        """Display system context."""
        table = Table(title="System Context", show_header=True, header_style="bold blue")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")
        
        for key, value in context.items():
            if key == "platform":
                table.add_row(key.title(), str(value))
            elif "percent" in key or "usage" in key:
                table.add_row(key.replace("_", " ").title(), f"{value:.1f}%")
            else:
                table.add_row(key.replace("_", " ").title(), str(value))
        
        self.console.print(table)
    
    def show_model_info(self):
        """Display model information."""
        if self.model:
            total_params = sum(p.numel() for p in self.model.parameters())
            trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)
            
            info = {
                "Model Path": str(self.model_path),
                "Device": str(self.device),
                "Vocabulary Size": len(self.vocab) if self.vocab else "Unknown",
                "Total Parameters": f"{total_params:,}",
                "Trainable Parameters": f"{trainable_params:,}",
                "Model Size": f"{(total_params * 4) / (1024**2):.2f} MB"
            }
        else:
            info = {
                "Status": "Fallback Mode",
                "Reason": "Model not loaded",
                "Capabilities": "Rule-based suggestions only"
            }
        
        table = Table(title="Model Information", show_header=True, header_style="bold magenta")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="white")
        
        for key, value in info.items():
            table.add_row(key, value)
        
        self.console.print(table)

def main():
    parser = argparse.ArgumentParser(description="PowerShell AI Assistant")
    parser.add_argument("--model", default="models/powershell_ai_model.pt", 
                       help="Path to model file")
    parser.add_argument("--suggest", help="Suggest command for a task")
    parser.add_argument("--complete", help="Complete partial command")
    parser.add_argument("--fix", help="Fix PowerShell syntax")
    
    args = parser.parse_args()
    
    assistant = PowerShellAIAssistant(model_path=args.model)
    
    if args.suggest:
        suggestion = assistant.suggest_command(args.suggest)
        print(f"Suggested command: {suggestion}")
    elif args.complete:
        completion = assistant.generate_completion(args.complete)
        print(f"Completion: {completion}")
    elif args.fix:
        fixed = assistant.fix_syntax(args.fix)
        print(f"Fixed code: {fixed}")
    else:
        assistant.interactive_session()

if __name__ == "__main__":
    main()