import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import TensorDataset, DataLoader
import joblib

from backend.preprocessing.data_processor import DataProcessor
from backend.ml_model.model import HybridNetworkModel

def train_model(data_path='backend/data/synthetic_network_data.csv', model_save_path='backend/models/network_model.pth', encoder_save_path='backend/models/processor.joblib'):
    # Initialize processor
    processor = DataProcessor()
    
    # Load and preprocess data
    X_train, X_test, y_train, y_test = processor.load_and_preprocess(data_path)
    
    # Save the processor objects for inference
    os.makedirs(os.path.dirname(encoder_save_path), exist_ok=True)
    joblib.dump(processor, encoder_save_path)
    
    # Convert to PyTorch tensors
    X_train_tensor = torch.tensor(X_train, dtype=torch.float32)
    y_train_tensor = torch.tensor(y_train.values, dtype=torch.long)
    X_test_tensor = torch.tensor(X_test, dtype=torch.float32)
    y_test_tensor = torch.tensor(y_test.values, dtype=torch.long)
    
    # Create DataLoaders
    train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
    test_dataset = TensorDataset(X_test_tensor, y_test_tensor)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Initialize model
    input_size = X_train.shape[1]
    num_classes = len(set(y_train))
    model = HybridNetworkModel(input_size=input_size, num_classes=num_classes)
    
    # Loss and Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Training Loop with Early Stopping
    num_epochs = 100
    patience = 10
    best_loss = float('inf')
    epochs_no_improve = 0
    
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    
    print("Starting training...")
    for epoch in range(num_epochs):
        model.train()
        train_loss = 0.0
        correct_train = 0
        total_train = 0
        
        for inputs, labels in train_loader:
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item() * inputs.size(0)
            _, predicted = torch.max(outputs.data, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()
            
        train_loss = train_loss / len(train_loader.dataset)
        train_acc = 100 * correct_train / total_train
        
        # Validation Phase
        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0
        
        with torch.no_grad():
            for inputs, labels in test_loader:
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * inputs.size(0)
                _, predicted = torch.max(outputs.data, 1)
                total_val += labels.size(0)
                correct_val += (predicted == labels).sum().item()
                
        val_loss = val_loss / len(test_loader.dataset)
        val_acc = 100 * correct_val / total_val
        
        print(f'Epoch {epoch+1}/{num_epochs}: Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}% | Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%')
        
        # Early Stopping and Checkpointing
        if val_loss < best_loss:
            best_loss = val_loss
            epochs_no_improve = 0
            torch.save(model.state_dict(), model_save_path)
            print(f'   --> Model improved, saving checkpoint.')
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience:
                print(f'Early stopping triggered after {epoch+1} epochs.')
                break
                
    print(f"Training complete. Best validation loss: {best_loss:.4f}. Model saved to {model_save_path}")

if __name__ == "__main__":
    train_model()
