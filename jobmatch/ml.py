"""Entrenamiento e inferencia de compatibilidad; etiquetas sintéticas provisionales."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .features import features

FEATURES = ['skills_obligatorias','skills_deseables','experiencia_candidato','experiencia_requerida','titulacion_compatible','idiomas_compatibles','ubicacion_compatible','jornada_compatible','modalidad_compatible','salario_compatible','requisitos_incumplidos','requisitos_desconocidos']
CLASSES = ['baja','media','alta']
KEYS = ['perfil_id','oferta_id']
SEED = 42

def load_data(root):
    root = Path(root)
    data = pd.read_csv(root/'data/dataset_ml_balanceado.csv')
    splits = pd.read_csv(root/'results/particiones_balanceadas.csv')
    df = data.merge(splits, on=KEYS, how='outer', validate='one_to_one', indicator=True)
    if not df['_merge'].eq('both').all():
        raise ValueError('Particiones y dataset no coinciden')
    if df[FEATURES+['compatibilidad','split']].isna().any().any():
        raise ValueError('Valores ausentes')
    if set(df.split) != {'train','validation','test'} or set(df.compatibilidad) != set(CLASSES):
        raise ValueError('Clases o particiones incorrectas')
    for key in KEYS:
        if df.groupby(key).split.nunique().max() != 1:
            raise ValueError(f'Fuga de información: {key}')
    return df.drop(columns='_merge')

def candidates():
    return {
        'dummy': DummyClassifier(strategy='most_frequent'),
        'logistica': make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=SEED)),
        'arbol': DecisionTreeClassifier(max_depth=5, min_samples_leaf=5, random_state=SEED),
        'mlp': make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(32,16), max_iter=1500, random_state=SEED, alpha=0.01))}

def predict_compatibility(profile, offer, model_path=None):
    """Predicción reutilizable por el agente; probabilidades no calibradas."""
    path = model_path or Path(__file__).resolve().parents[1]/'models/mejor_modelo.joblib'
    model = joblib.load(path)  # Solo cargar archivos propios y de confianza.
    x = pd.DataFrame([features(profile, offer)], columns=FEATURES)
    return {'compatibilidad': str(model.predict(x)[0]), 'probabilidades': {str(k):float(v) for k,v in zip(model.classes_,model.predict_proba(x)[0])}}
