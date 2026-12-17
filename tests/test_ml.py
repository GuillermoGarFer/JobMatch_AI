from pathlib import Path
from jobmatch.ml import load_data, FEATURES, candidates, CLASSES
ROOT=Path(__file__).resolve().parents[1]

def test_particiones_ml():
    df=load_data(ROOT)
    assert len(FEATURES)==12 and len(df)==900
    assert df.groupby('split').size().to_dict()=={'train':540,'validation':180,'test':180}
    assert set(df.groupby(['split','compatibilidad']).size())=={60,180}

def test_modelos_ml():
    df=load_data(ROOT); train=df[df.split=='train']; val=df[df.split=='validation']
    for model in candidates().values():
        model.fit(train[FEATURES],train.compatibilidad)
        assert set(model.predict(val[FEATURES])).issubset(CLASSES)
        assert model.predict_proba(val[FEATURES]).shape==(180,3)
