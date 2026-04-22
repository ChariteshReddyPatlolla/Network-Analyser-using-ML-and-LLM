from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import torch
import torch.nn.functional as F
import joblib
import os

from backend.ml_model.model import HybridNetworkModel
from backend.llm_module.service import LLMService
from backend.api.real_network import get_real_network_data

router = APIRouter()

# Initialize models (will be loaded on first request to save startup time or if they exist)
ml_model = None
data_processor = None
llm_service = LLMService()

class NetworkData(BaseModel):
    Latency: float
    Bandwidth: float
    PacketLoss: float
    Jitter: float
    Throughput: float
    SignalStrength: float
    NetworkType: str

class PredictionResponse(BaseModel):
    status: str
    confidence: float

class AnalysisResponse(BaseModel):
    insights: str

def load_ml_artifacts():
    global ml_model, data_processor
    
    model_path = 'backend/models/network_model.pth'
    processor_path = 'backend/models/processor.joblib'
    
    if not os.path.exists(model_path) or not os.path.exists(processor_path):
        raise HTTPException(status_code=500, detail="ML model or processor not found. Please train the model first.")
        
    if data_processor is None:
        data_processor = joblib.load(processor_path)
        
    if ml_model is None:
        # Recreate model architecture
        # We need the number of features and classes. 
        # Features = 7 (after scaling). Classes = 3
        ml_model = HybridNetworkModel(input_size=7, num_classes=3)
        ml_model.load_state_dict(torch.load(model_path, weights_only=True))
        ml_model.eval()

@router.post("/predict", response_model=PredictionResponse)
async def predict_network_status(data: NetworkData):
    load_ml_artifacts()
    
    try:
        # Preprocess input
        data_dict = data.model_dump()
        x_scaled = data_processor.preprocess_inference(data_dict)
        
        # Convert to tensor
        x_tensor = torch.tensor(x_scaled, dtype=torch.float32)
        
        # Predict
        with torch.no_grad():
            outputs = ml_model(x_tensor)
            probabilities = F.softmax(outputs, dim=1)
            confidence, predicted_class_idx = torch.max(probabilities, 1)
            
            confidence_score = confidence.item() * 100
            
            # Decode target label
            status = data_processor.label_encoder_target.inverse_transform([predicted_class_idx.item()])[0]
            
        return PredictionResponse(status=status, confidence=confidence_score)
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_network(data: NetworkData):
    # 1. Get Prediction
    try:
        pred_response = await predict_network_status(data)
    except HTTPException as e:
        raise e
        
    # 2. Get LLM Explanation
    try:
        data_dict = data.model_dump()
        explanation = llm_service.generate_explanation(
            network_data=data_dict,
            ml_prediction=pred_response.status,
            confidence_score=pred_response.confidence
        )
        return AnalysisResponse(insights=explanation)
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"LLM analysis error: {str(e)}")

@router.get("/realtime_data", response_model=NetworkData)
async def get_realtime_data():
    try:
        data = get_real_network_data()
        return NetworkData(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch realtime data: {str(e)}")
