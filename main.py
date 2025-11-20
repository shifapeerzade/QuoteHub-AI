# main.py
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any, List

app = FastAPI(
    title="QuoteHub Mock AI Service",
    description="Mock AI endpoints for Phase 1: /ai/parse and /ai/form/enrich",
    version="1.0"
)

class ParseRequest(BaseModel):
    text: str

class EnrichRequest(BaseModel):
    entities: Dict[str, Any] = {}

@app.get("/")
def root():
    return {"message": "Mock AI Service running successfully", "endpoints": ["/ai/parse", "/ai/form/enrich"]}

@app.post("/ai/parse")
def ai_parse(req: ParseRequest):
    """
    Simple rule-based parser (mock AI).
    Input: { "text": "..." }
    Output: { "intent": "...", "entities": {...}, "confidence": 0.9 }
    """
    text = req.text.lower()
    intent = "create_project"
    entities = {}

    # very simple keyword-based extraction (mock)
    if "parking" in text or "garage" in text:
        entities["area"] = "parking"
    if "terrace" in text or "roof" in text:
        entities["area"] = "terrace"
    if "gate" in text or "entrance" in text or "main gate" in text:
        entities["area"] = "gate"
    if "light" in text or "lighting" in text or "bulb" in text:
        entities["workType"] = "lighting"
    if "cctv" in text or "camera" in text or "surveillance" in text:
        entities["workType"] = "CCTV"
    if "solar" in text:
        entities["workType"] = "solar installation"
    if "economical" in text or "cheap" in text or "low cost" in text:
        entities["budget"] = "low"
    if "expensive" in text or "high end" in text or "premium" in text:
        entities["budget"] = "high"
    # brand detection (very naive)
    for brand in ["havells", "syska", "philips", "sony"]:
        if brand in text:
            entities["brandPreference"] = brand

    # timeline detection (very naive)
    if "week" in text or "weeks" in text:
        entities["timeline"] = "some weeks"
    if "immediately" in text or "now" in text:
        entities["timeline"] = "immediate"

    # default values for clarity
    if "area" not in entities:
        entities["area"] = "unspecified"
    if "workType" not in entities:
        entities["workType"] = "unspecified"
    if "budget" not in entities:
        entities["budget"] = "unspecified"
    if "brandPreference" not in entities:
        entities["brandPreference"] = "none"
    if "timeline" not in entities:
        entities["timeline"] = "unspecified"

    return {"intent": intent, "entities": entities, "confidence": 0.9}

@app.post("/ai/form/enrich")
def ai_form_enrich(req: EnrichRequest):
    """
    Input: { "entities": { "workType": "lighting", ... } }
    Output: { "formId": "...", "fields": [ {name,label,type,options?}, ... ] }
    """
    work_type = req.entities.get("workType", "").lower()

    # form schemas for common work types
    if "lighting" in work_type:
        fields = [
            {"name": "area", "label": "Project Area", "type": "text", "required": True},
            {"name": "budgetRange", "label": "Budget Range", "type": "dropdown", "options": ["<₹10k", "₹10k–₹50k", ">₹50k"]},
            {"name": "brandPreference", "label": "Preferred Brand", "type": "text", "required": False},
            {"name": "timeline", "label": "Timeline (weeks)", "type": "number", "required": False}
        ]
        form_id = "lighting_form_v1"
    elif "cctv" in work_type or "camera" in work_type:
        fields = [
            {"name": "area", "label": "Project Area", "type": "text", "required": True},
            {"name": "cameraCount", "label": "Number of Cameras", "type": "number", "required": True},
            {"name": "storageDays", "label": "Recording Storage (days)", "type": "number", "required": False},
            {"name": "budgetRange", "label": "Budget Range", "type": "dropdown", "options": ["Low", "Medium", "High"]}
        ]
        form_id = "cctv_form_v1"
    elif "solar" in work_type:
        fields = [
            {"name": "area", "label": "Area for panels (sq.m)", "type": "number", "required": True},
            {"name": "expectedLoad", "label": "Expected Load (kW)", "type": "number", "required": False},
            {"name": "budgetRange", "label": "Budget Range", "type": "dropdown", "options": ["<₹50k", "₹50k–₹2L", ">₹2L"]}
        ]
        form_id = "solar_form_v1"
    else:
        fields = [
            {"name": "description", "label": "Project Description", "type": "textarea", "required": True},
            {"name": "area", "label": "Project Area", "type": "text", "required": False},
            {"name": "timeline", "label": "Timeline (weeks)", "type": "number", "required": False}
        ]
        form_id = "default_form_v1"

    return {"formId": form_id, "fields": fields}
