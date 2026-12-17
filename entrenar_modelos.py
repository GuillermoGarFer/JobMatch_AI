"""Ejecutar desde la raíz: python -u entrenar_modelos.py"""
import json
from pathlib import Path
from time import perf_counter
from html import escape
import joblib
import pandas as pd
import sklearn
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report, confusion_matrix
from jobmatch.ml import FEATURES, CLASSES, load_data, candidates, SEED

ROOT = Path(__file__).resolve().parent

def evaluate(model, frame):
    start = perf_counter()
    pred = model.predict(frame[FEATURES])
    elapsed = perf_counter()-start
    y = frame.compatibilidad
    p,r,f,_ = precision_recall_fscore_support(y,pred,labels=CLASSES,average='macro',zero_division=0)
    return dict(accuracy=accuracy_score(y,pred),precision_macro=p,recall_macro=r,f1_macro=f,prediccion_segundos=elapsed), classification_report(y,pred,labels=CLASSES,output_dict=True,zero_division=0), confusion_matrix(y,pred,labels=CLASSES), pred

def main():
    df = load_data(ROOT)
    out = ROOT/'results/ml'; out.mkdir(parents=True,exist_ok=True)
    models = ROOT/'models'; models.mkdir(exist_ok=True)
    train = df[df.split=='train']; val = df[df.split=='validation']; test = df[df.split=='test']
    fitted = {}; rows=[]; details={}
    for name,model in candidates().items():
        start=perf_counter(); model.fit(train[FEATURES],train.compatibilidad); duration=perf_counter()-start
        fitted[name]=model
        metrics,report,cm,pred=evaluate(model,val)
        rows.append(dict(modelo=name,split='validation',entrenamiento_segundos=duration,**metrics))
        details[name]={'validation':report}
        pd.DataFrame(cm,index=CLASSES,columns=CLASSES).to_csv(out/f'matriz_{name}_validation.csv',index_label='real/predicha')
        joblib.dump(model,models/f'{name}.joblib')
    best=max(rows,key=lambda row:row['f1_macro'])['modelo']
    joblib.dump(fitted[best],models/'mejor_modelo.joblib')
    # Comparación final de todos los modelos ya fijados; no ajustar después con test.
    for name,model in fitted.items():
        metrics,report,cm,pred=evaluate(model,test)
        rows.append(dict(modelo=name,split='test',entrenamiento_segundos=next(r['entrenamiento_segundos'] for r in rows if r['modelo']==name),**metrics))
        details[name]['test']=report
        pd.DataFrame(cm,index=CLASSES,columns=CLASSES).to_csv(out/f'matriz_{name}_test.csv',index_label='real/predicha')
        predictions=test[['perfil_id','oferta_id','compatibilidad']].copy(); predictions['prediccion']=pred
        predictions.to_csv(out/f'predicciones_{name}_test.csv',index=False)
    table=pd.DataFrame(rows); table.to_csv(out/'metricas.csv',index=False)
    (out/'informe_metricas.json').write_text(json.dumps({'mejor_modelo':best,'semilla':SEED,'sklearn':sklearn.__version__,'etiquetas':'reglas_provisionales','por_clase':details},indent=2,ensure_ascii=False),encoding='utf-8')
    # HTML autónomo: gráficas y matrices sin dependencias adicionales.
    html=['<!doctype html><html lang="es"><meta charset="utf-8"><title>JobMatch ML</title><style>body{font:16px Arial;max-width:1000px;margin:32px auto;padding:16px}table{border-collapse:collapse;margin:12px 0}td,th{padding:9px;border:1px solid #ccc;text-align:right}progress{width:55%;height:20px}section{margin-bottom:30px}</style><h1>Evaluación de modelos JobMatch AI</h1>',f'<p>Seleccionado por validación: <b>{escape(best)}</b>. Etiquetas provisionales basadas en reglas.</p>']
    for split in ['validation','test']:
        html.append(f'<h2>{split}</h2>')
        for metric in ['accuracy','precision_macro','recall_macro','f1_macro']:
            html.append(f'<h3>{metric}</h3>')
            for row in rows:
                if row['split']==split:
                    v=row[metric]; html.append(f'<div>{row["modelo"]} <progress max="1" value="{v}"></progress> {v:.3f}</div>')
        for name in fitted:
            cm=pd.read_csv(out/f'matriz_{name}_{split}.csv',index_col=0)
            html.append(f'<h3>Matriz: {name} (filas reales, columnas predichas)</h3>'+cm.to_html())
    (out/'comparativa.html').write_text(''.join(html)+'</html>',encoding='utf-8')
    print(table.to_string(index=False)); print('\nMejor modelo por validación:',best)

if __name__=='__main__': main()
