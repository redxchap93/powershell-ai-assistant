#!/usr/bin/env python3
"""
Train a tiny transformer model on PowerShell data.
"""

import os
import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from pathlib import Path
import random
from typing import List, Dict, Tuple
import pickle

class PowerShellDataset(Dataset):
    def __init__(self, data_dir: str, vocab_size: int = 10000, max_length: int = 512):
        self.data_dir = Path(data_dir)
        self.vocab_size = vocab_size
        self.max_length = max_length
        self.vocab = {}
        self.reverse_vocab = {}
        self.data = []
        
        self.load_data()
        self.build_vocab()
        
    def load_data(self):
        """Load all training data."""
        data_files = [
            self.data_dir / "help_examples.json",
            self.data_dir / "github_scripts.json", 
            self.data_dir / "stackoverflow_qa.json"
        ]
        
        for file_path in data_files:
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.data.extend(data)
        
        print(f"Loaded {len(self.data)} training samples")
    
    def build_vocab(self):
        """Build vocabulary from training data."""
        print("Building vocabulary...")
        
        # Common PowerShell tokens
        common_tokens = [
            # Cmdlets
            "Get-", "Set-", "New-", "Remove-", "Start-", "Stop-", "Test-", "Import-", "Export-",
            # Parameters
            "-Path", "-Name", "-Value", "-Filter", "-Recurse", "-Force", "-ErrorAction",
            # Operators
            "|", ">", ">>", "$", "@", "{", "}", "[", "]", "(", ")", "=", "-eq", "-ne", "-lt", "-gt",
            # Keywords
            "if", "else", "foreach", "while", "do", "until", "switch", "function", "param",
            # Common words
            "Process", "Service", "Item", "Content", "Object", "Property", "Computer", "System"
        ]
        
        # Add common tokens
        for i, token in enumerate(common_tokens):
            self.vocab[token] = i
            self.reverse_vocab[i] = token
        
        # Add remaining vocabulary from data
        next_id = len(common_tokens)
        token_counts = {}
        
        for sample in self.data:
            text = self.get_sample_text(sample)
            tokens = self.tokenize(text)
            for token in tokens:
                if token not in self.vocab:
                    token_counts[token] = token_counts.get(token, 0) + 1
        
        # Add most frequent tokens
        sorted_tokens = sorted(token_counts.items(), key=lambda x: x[1], reverse=True)
        for token, count in sorted_tokens[:self.vocab_size - next_id]:
            self.vocab[token] = next_id
            self.reverse_vocab[next_id] = token
            next_id += 1
        
        print(f"Vocabulary size: {len(self.vocab)}")
    
    def get_sample_text(self, sample: Dict) -> str:
        """Extract text from a sample."""
        if "examples" in sample:
            return sample.get("cmdlet", "") + " " + sample.get("examples", "")
        elif "content" in sample:
            return sample.get("content", "")
        elif "question" in sample and "answer" in sample:
            return sample["question"] + " " + sample["answer"]
        return str(sample)
    
    def tokenize(self, text: str) -> List[str]:
        """Simple tokenizer for PowerShell."""
        # Split by whitespace, but keep special PowerShell tokens together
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
    
    def encode(self, text: str) -> List[int]:
        """Encode text to token IDs."""
        tokens = self.tokenize(text)
        ids = [self.vocab.get(token, 0) for token in tokens[:self.max_length]]
        
        # Pad or truncate
        if len(ids) < self.max_length:
            ids += [0] * (self.max_length - len(ids))
        else:
            ids = ids[:self.max_length]
        
        return ids
    
    def decode(self, ids: List[int]) -> str:
        """Decode token IDs to text."""
        tokens = [self.reverse_vocab.get(id, "<UNK>") for id in ids if id != 0]
        return " ".join(tokens)
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        sample = self.data[idx]
        text = self.get_sample_text(sample)
        encoded = self.encode(text)
        
        # For language modeling, input is all but last token, target is all but first
        input_ids = encoded[:-1]
        target_ids = encoded[1:]
        
        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "target_ids": torch.tensor(target_ids, dtype=torch.long)
        }

class TinyTransformer(nn.Module):
    def __init__(self, vocab_size: int = 10000, hidden_size: int = 256, 
                 num_layers: int = 4, num_heads: int = 4, max_length: int = 512):
        super().__init__()
        
        self.vocab_size = vocab_size
        self.hidden_size = hidden_size
        self.max_length = max_length
        
        # Embeddings
        self.token_embedding = nn.Embedding(vocab_size, hidden_size)
        self.position_embedding = nn.Embedding(max_length, hidden_size)
        
        # Transformer layers
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_size,
            nhead=num_heads,
            dim_feedforward=hidden_size * 4,
            dropout=0.1,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
        # Output
        self.output_layer = nn.Linear(hidden_size, vocab_size)
        
    def forward(self, x):
        batch_size, seq_len = x.shape
        
        # Create position IDs
        positions = torch.arange(seq_len, device=x.device).unsqueeze(0).expand(batch_size, -1)
        
        # Get embeddings
        token_embeds = self.token_embedding(x)
        pos_embeds = self.position_embedding(positions)
        
        # Combine embeddings
        x = token_embeds + pos_embeds
        
        # Transformer
        x = self.transformer(x)
        
        # Output
        logits = self.output_layer(x)
        
        return logits

def train_model():
    """Train the PowerShell AI model."""
    print("Initializing PowerShell AI model training...")
    
    # Configuration
    config = {
        "vocab_size": 10000,
        "hidden_size": 256,
        "num_layers": 4,
        "num_heads": 4,
        "max_length": 512,
        "batch_size": 8,
        "learning_rate": 0.0001,
        "epochs": 10,
        "data_dir": "data/training",
        "model_dir": "models"
    }
    
    # Create directories
    Path(config["model_dir"]).mkdir(parents=True, exist_ok=True)
    
    # Check for GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Load dataset
    print("Loading dataset...")
    dataset = PowerShellDataset(
        data_dir=config["data_dir"],
        vocab_size=config["vocab_size"],
        max_length=config["max_length"]
    )
    
    # Save vocabulary
    with open(Path(config["model_dir"]) / "vocab.pkl", "wb") as f:
        pickle.dump({"vocab": dataset.vocab, "reverse_vocab": dataset.reverse_vocab}, f)
    
    # Create data loader
    dataloader = DataLoader(
        dataset,
        batch_size=config["batch_size"],
        shuffle=True,
        num_workers=0
    )
    
    # Initialize model
    print("Initializing model...")
    model = TinyTransformer(
        vocab_size=config["vocab_size"],
        hidden_size=config["hidden_size"],
        num_layers=config["num_layers"],
        num_heads=config["num_heads"],
        max_length=config["max_length"]
    ).to(device)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=config["learning_rate"])
    
    # Training loop
    print("Starting training...")
    for epoch in range(config["epochs"]):
        model.train()
        total_loss = 0
        
        for batch_idx, batch in enumerate(dataloader):
            input_ids = batch["input_ids"].to(device)
            target_ids = batch["target_ids"].to(device)
            
            # Forward pass
            logits = model(input_ids)
            
            # Reshape for loss calculation
            logits = logits.reshape(-1, config["vocab_size"])
            targets = target_ids.reshape(-1)
            
            # Calculate loss
            loss = criterion(logits, targets)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            if batch_idx % 10 == 0:
                print(f"Epoch {epoch+1}, Batch {batch_idx}, Loss: {loss.item():.4f}")
        
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch {epoch+1} completed. Average loss: {avg_loss:.4f}")
        
        # Save checkpoint
        checkpoint_path = Path(config["model_dir"]) / f"model_epoch_{epoch+1}.pt"
        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "loss": avg_loss,
            "config": config
        }, checkpoint_path)
    
    # Save final model
    final_path = Path(config["model_dir"]) / "powershell_ai_model.pt"
    torch.save({
        "model_state_dict": model.state_dict(),
        "config": config,
        "vocab_size": config["vocab_size"]
    }, final_path)
    
    print(f"Training complete! Model saved to {final_path}")
    
    # Test the model
    print("\\nTesting model with sample generation...")
    model.eval()
    with torch.no_grad():
        # Generate a sample
        test_input = "Get-ChildItem"
        test_ids = dataset.encode(test_input)
        test_tensor = torch.tensor([test_ids], device=device)
        
        # Generate continuation
        for _ in range(20):
            logits = model(test_tensor)
            next_token = torch.argmax(logits[:, -1, :], dim=-1)
            test_tensor = torch.cat([test_tensor, next_token.unsqueeze(0)], dim=1)
        
        generated = dataset.decode(test_tensor[0].cpu().tolist())
        print(f"Generated: {generated}")

if __name__ == "__main__":
    train_model()