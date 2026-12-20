import csv
from pathlib import Path
from sklearn.metrics import accuracy_score, f1_score

from wine_service import wine_model, prepare_wine_text

def test_wine_model():
    
    path = Path(__file__).parent / 'wine_test.csv'
    
    X_test = []
    y_test = []
    
    with open(path, encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            text = prepare_wine_text(
                row['title'],
                row['country'],
                row['province']
            )
            
            X_test.append(text)
            y_test.append(row['variety'])
            
    y_pred = wine_model.predict(X_test)
    
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='macro')
    
    print(f'Acurácia: {accuracy:.2%}')
    print(f'F1-score macro: {f1:.2%}')
    
    assert accuracy >= 0.68
    assert f1 >= 0.67