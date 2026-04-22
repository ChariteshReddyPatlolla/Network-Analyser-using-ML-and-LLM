import os
import requests
import json

class LLMService:
    def __init__(self, model_name="llama3.1:8b"):
        # Using llama3 based on user request.
        self.model_name = os.getenv("OLLAMA_MODEL", model_name)
        self.api_url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")

    def generate_explanation(self, network_data, ml_prediction, confidence_score):
        """
        Generates a human-readable explanation and optimization suggestions based on network metrics and ML prediction.
        """
        prompt = f"""
You are an expert AI Network Analyst and Optimizer. I will provide you with the current network metrics from the user's PC and a Machine Learning model's prediction of the network status.
Your task is to generate a simple, user-friendly explanation of the network condition and provide clear, actionable optimization suggestions so the user can easily understand how to improve their network.

### Current Network Metrics:
- Latency: {network_data.get('Latency')} ms (Ping to 8.8.8.8)
- Bandwidth (Estimated): {network_data.get('Bandwidth')} Mbps
- Packet Loss: {network_data.get('PacketLoss')} %
- Jitter: {network_data.get('Jitter')} ms
- Throughput (Current I/O): {network_data.get('Throughput')} Mbps
- Signal Strength: {network_data.get('SignalStrength')} dBm
- Network Interface Type: {network_data.get('NetworkType')}

### ML Model Prediction:
- Network Status: {ml_prediction}
- Confidence Score: {confidence_score:.2f}%

Based on these details, please provide your response strictly in the following structure:

1. **Explanation**: A simple explanation of the current network condition and what it means for the user (e.g., streaming, gaming).
2. **Main Issues**: Identify the main bottlenecks based on the metrics (e.g., high latency, low signal strength). If the network is 'Good', just state that it is performing well.
3. **Optimization Suggestions**: 3 specific, actionable steps the user can take to improve or stabilize their network right now (e.g., move closer to router, close background apps).
4. **Priority Actions**: The single most important action to take immediately.

Keep the tone professional, helpful, and free of overly complex jargon.
"""

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False
        }

        try:
            # Increased timeout because local LLMs can take time to generate
            response = requests.post(self.api_url, json=payload, timeout=300)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "Could not generate a response.")
        except requests.exceptions.RequestException as e:
            return f"Error communicating with Ollama LLM: {str(e)}. Please ensure Ollama is running and the model '{self.model_name}' is installed."

if __name__ == "__main__":
    # Test the service
    llm = LLMService()
    sample_data = {
        'Latency': 45.2, 'Bandwidth': 120.5, 'PacketLoss': 1.5, 
        'Jitter': 8.2, 'Throughput': 95.0, 'SignalStrength': -75, 'NetworkType': '4G'
    }
    print("Testing LLM generation (Requires Ollama running)...")
    try:
        print(llm.generate_explanation(sample_data, "Poor", 85.5))
    except Exception as e:
        print("Failed:", e)
