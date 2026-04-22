import torch
import torch.nn as nn

class HybridNetworkModel(nn.Module):
    def __init__(self, input_size, num_classes=3):
        super(HybridNetworkModel, self).__init__()
        
        # Dense Layer 1
        self.fc1 = nn.Linear(input_size, 128)
        self.relu1 = nn.ReLU()
        self.bn1 = nn.BatchNorm1d(128)
        self.dropout = nn.Dropout(0.3)
        
        # Dense Layer 2
        self.fc2 = nn.Linear(128, 64)
        self.relu2 = nn.ReLU()
        
        # LSTM Layer
        # Note: LSTM expects input of shape (seq_len, batch, input_size) or (batch, seq_len, input_size)
        # Since our data is not naturally sequential per row, we will treat each row as a sequence of length 1
        # Input size to LSTM is 64 (output of fc2)
        self.lstm = nn.LSTM(input_size=64, hidden_size=64, batch_first=True)
        
        # Dense Layer 3
        self.fc3 = nn.Linear(64, 32)
        self.relu3 = nn.ReLU()
        
        # Output Layer
        self.fc4 = nn.Linear(32, num_classes)
        
    def forward(self, x):
        # x shape: (batch_size, input_size)
        
        out = self.fc1(x)
        out = self.relu1(out)
        out = self.bn1(out)
        out = self.dropout(out)
        
        out = self.fc2(out)
        out = self.relu2(out)
        
        # Prepare for LSTM (batch_size, seq_len=1, features=64)
        out = out.unsqueeze(1)
        
        # LSTM layer
        out, (hn, cn) = self.lstm(out)
        
        # Take the output of the last time step
        out = out[:, -1, :]
        
        out = self.fc3(out)
        out = self.relu3(out)
        
        out = self.fc4(out)
        return out
