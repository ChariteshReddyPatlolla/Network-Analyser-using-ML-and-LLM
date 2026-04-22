import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import os

# Define expected features
FEATURES = [
    'Latency', 'Bandwidth', 'PacketLoss', 'Jitter', 'Throughput', 'SignalStrength', 'NetworkType'
]

TARGET_COL = 'NetworkStatus'

def generate_synthetic_data(num_samples=1000, output_path='data/synthetic_network_data.csv'):
    """
    Generates synthetic 5G network KPI data mimicking real-world patterns.
    """
    np.random.seed(42)
    
    # Base network types
    network_types = ['WiFi', '4G', '5G']
    
    data = {
        'NetworkType': np.random.choice(network_types, num_samples, p=[0.2, 0.3, 0.5])
    }
    df = pd.DataFrame(data)
    
    # Features dependent on network type
    def generate_features(row):
        ntype = row['NetworkType']
        if ntype == '5G':
            latency = np.random.normal(15, 5) # ms
            bandwidth = np.random.normal(500, 100) # Mbps
            packet_loss = np.random.uniform(0, 0.5) # %
            jitter = np.random.normal(2, 1) # ms
            throughput = bandwidth * np.random.uniform(0.8, 1.0)
            signal_strength = np.random.normal(-70, 10) # dBm
        elif ntype == '4G':
            latency = np.random.normal(40, 10)
            bandwidth = np.random.normal(100, 30)
            packet_loss = np.random.uniform(0.1, 2.0)
            jitter = np.random.normal(5, 2)
            throughput = bandwidth * np.random.uniform(0.6, 0.9)
            signal_strength = np.random.normal(-85, 15)
        else: # WiFi
            latency = np.random.normal(25, 15)
            bandwidth = np.random.normal(150, 50)
            packet_loss = np.random.uniform(0, 3.0)
            jitter = np.random.normal(8, 4)
            throughput = bandwidth * np.random.uniform(0.5, 0.9)
            signal_strength = np.random.normal(-60, 20)
            
        return pd.Series([
            max(1, latency), 
            max(5, bandwidth), 
            max(0, packet_loss), 
            max(0, jitter), 
            max(1, throughput), 
            min(-30, signal_strength)
        ])
        
    df[['Latency', 'Bandwidth', 'PacketLoss', 'Jitter', 'Throughput', 'SignalStrength']] = df.apply(generate_features, axis=1)
    
    # Calculate a composite "Network Status" (Target Variable)
    # Lower latency, higher bandwidth, lower packet loss is better
    def calculate_status(row):
        score = 0
        if row['Latency'] < 25: score += 1
        elif row['Latency'] > 50: score -= 1
        
        if row['Bandwidth'] > 200: score += 1
        elif row['Bandwidth'] < 50: score -= 1
        
        if row['PacketLoss'] < 0.5: score += 1
        elif row['PacketLoss'] > 2: score -= 1
        
        if score >= 1:
            return 'Good'
        elif score <= -1:
            return 'Poor'
        else:
            return 'Moderate'
            
    df[TARGET_COL] = df.apply(calculate_status, axis=1)
    
    # Introduce some missing values to test preprocessing
    for col in FEATURES:
        if col != 'NetworkType':
            mask = np.random.rand(num_samples) < 0.05 # 5% missing
            df.loc[mask, col] = np.nan
            
    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Synthetic dataset generated and saved to {output_path}")
    return df


class DataProcessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoder_target = LabelEncoder()
        self.label_encoder_network = LabelEncoder()
        
    def load_and_preprocess(self, data_path='data/synthetic_network_data.csv'):
        if not os.path.exists(data_path):
            generate_synthetic_data(1000, data_path)
            
        df = pd.read_csv(data_path)
        
        # 1. Handle missing values (impute with median for numeric)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
        
        # Handle categorical missing (mode)
        cat_cols = df.select_dtypes(include=['object']).columns
        df[cat_cols] = df[cat_cols].fillna(df[cat_cols].mode().iloc[0])
        
        # 2. Encode categorical features
        df['NetworkType_Encoded'] = self.label_encoder_network.fit_transform(df['NetworkType'])
        df['Target_Encoded'] = self.label_encoder_target.fit_transform(df[TARGET_COL])
        
        features_to_scale = ['Latency', 'Bandwidth', 'PacketLoss', 'Jitter', 'Throughput', 'SignalStrength', 'NetworkType_Encoded']
        
        # 3. Train/Test split
        X = df[features_to_scale]
        y = df['Target_Encoded']
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # 4. Normalize/standardize numerical features
        # We only fit on train to prevent data leakage
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test
        
    def preprocess_inference(self, data_dict):
        # Format the incoming data dict
        df = pd.DataFrame([data_dict])
        df['NetworkType_Encoded'] = self.label_encoder_network.transform(df['NetworkType'])
        
        features_to_scale = ['Latency', 'Bandwidth', 'PacketLoss', 'Jitter', 'Throughput', 'SignalStrength', 'NetworkType_Encoded']
        X = df[features_to_scale]
        
        X_scaled = self.scaler.transform(X)
        return X_scaled

if __name__ == "__main__":
    generate_synthetic_data()
