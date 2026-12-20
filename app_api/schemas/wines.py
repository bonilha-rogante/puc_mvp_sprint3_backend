from pydantic import BaseModel, Field

class WinePredictSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    country: str = Field(..., min_length=1, max_length=100)
    province: str = Field(..., min_length=1, max_length=150)
    
    
class WinePredictionSchema(BaseModel):
    variety: str