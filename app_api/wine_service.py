import joblib
from pathlib import Path

model_path = Path(__file__).parent /'ml'/'wine_model.joblib'

wine_model = joblib.load(model_path) 

varieties = [
    'Cabernet Sauvignon',
    'Chardonnay',
    'Pinot Noir',
    'Riesling',
    'Sauvignon Blanc'
]

def prepare_wine_text(title, country, province):
    text = f'{title} {country} {province}'.lower()
    
    for variety in varieties:
        text = text.replace(variety.lower(), '')
        
    return text


def predict_variety(title, country, province):
    text = prepare_wine_text(title, country, province)
    
    prediction = wine_model.predict([text])
    
    return prediction[0]
        