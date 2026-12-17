"""Interfaz local de JobMatch AI. Ejecutar con python -m streamlit run app.py."""
import json
from datetime import datetime
from uuid import uuid4
import joblib
import pandas as pd
import altair as alt
import streamlit as st
from jobmatch.config import ROOT
from jobmatch.catalogo import filtrar, ranking

st.set_page_config(page_title='JobMatch AI',page_icon='💼',layout='wide')

@st.cache_data
def cargar(nombre):
    return json.loads((ROOT/'data'/nombre).read_text(encoding='utf-8'))

@st.cache_resource
def cargar_modelo(version):
    return joblib.load(ROOT/'models/mejor_modelo.joblib')

perfiles=cargar('perfiles_balanceados.json')
ofertas=cargar('ofertas_balanceadas.json')
por_id={o['id']:o for o in ofertas}
areas=sorted({o['area'] for o in ofertas})
ciudades=sorted({o['ciudad'] for o in ofertas})
skills=sorted({s for o in ofertas for s in o['obligatorias']+o['deseables']})
st.sidebar.title('JobMatch AI')
st.sidebar.caption('Asistente local de empleo · Prototipo académico')
pagina=st.sidebar.radio('Navegación',['Inicio','Mi perfil','Buscar ofertas','Análisis','Historial','Métricas'])
if 'perfil' not in st.session_state: st.session_state.perfil=next(p for p in perfiles if p['id']=='B075')
p=st.session_state.perfil
st.sidebar.info(f"Perfil activo: {p['id']} · {p['area']}")
st.caption('Datos sintéticos · Modelo experimental · No representa probabilidades de contratación')

def mostrar(r):
    st.subheader('Compatibilidad '+r['prediccion']['compatibilidad'])
    probs=r['prediccion']['probabilidades']
    cols=st.columns(3)
    for col,k in zip(cols,['alta','media','baja']): col.metric(k.capitalize(),f'{probs[k]:.2%}')
    # Mantener el mismo orden que las métricas y una escala común de 0 a 100 %.
    orden = ['Alta', 'Media', 'Baja']
    datos = pd.DataFrame({'Compatibilidad': orden,
                          'Probabilidad estimada': [probs[k.lower()] for k in orden]})
    grafica = alt.Chart(datos).mark_bar().encode(
        x=alt.X('Compatibilidad:N', sort=orden, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y('Probabilidad estimada:Q', scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format='.0%'), title='Probabilidad estimada'),
        color=alt.Color('Compatibilidad:N', scale=alt.Scale(domain=orden,
                        range=['#29965d', '#dfa52e', '#d65353']), legend=None),
        tooltip=[alt.Tooltip('Compatibilidad:N'),
                 alt.Tooltip('Probabilidad estimada:Q', format='.2%')]
    )
    st.altair_chart(grafica, use_container_width=True)
    a,b=st.columns(2)
    a.write('**Competencias cumplidas**'); a.write(', '.join(r['analisis']['cumplidas']) or 'Ninguna')
    b.write('**Competencias faltantes**'); b.write(', '.join(r['analisis']['faltantes']) or 'Ninguna')
    st.subheader('Recomendaciones')
    for rec in r['recomendaciones']: st.write('• '+rec)
    if r['caracteristicas']['salario_compatible']==-1: st.info('Compatibilidad salarial desconocida; conviene confirmarla.')
    with st.expander('Características del modelo'): st.json(r['caracteristicas'])
    with st.expander('Evidencias de Qdrant'):
        for e in r['evidencias']:
            st.write(e['id']); st.json(json.loads(e['text'])); st.caption(f"Similitud: {e['score']:.4f}")
    with st.expander('Traza y reintentos'): st.json(r['traza'])
    st.download_button('Descargar informe JSON',json.dumps(r,ensure_ascii=False,indent=2),file_name=f"{r['perfil_id']}_{r['oferta_id']}.json",mime='application/json')

if pagina=='Inicio':
    st.title('Encuentra ofertas compatibles contigo')
    a,b,c=st.columns(3); a.metric('Ofertas de ejemplo',len(ofertas)); b.metric('Perfiles de ejemplo',len(perfiles)); c.metric('Áreas profesionales',len(areas))
    st.subheader('Cómo funciona')
    st.write('Selecciona o crea un perfil → filtra y ordena ofertas con ML → analiza una oferta con Qdrant y Gemma 3 → consulta las recomendaciones verificadas.')
    st.info('Las ofertas son ficticias. No se realizan inscripciones ni búsquedas en portales externos.')
elif pagina=='Mi perfil':
    st.title('Mi perfil')
    modo=st.radio('Origen',['Dataset','Personalizado'],horizontal=True)
    if modo=='Dataset':
        elegido=st.selectbox('Candidato',perfiles,format_func=lambda x:f"{x['id']} · {x['area']} · {x['experiencia']} años")
        if st.button('Activar perfil'): st.session_state.perfil=elegido; st.rerun()
    else:
        with st.form('form_perfil_personalizado'):
            area=st.selectbox('Área',areas); sk=st.multiselect('Competencias',skills)
            exp=st.number_input('Años de experiencia',0,50,0)
            tit=st.selectbox('Titulación',[None,'DAM','DAW','ASIR','Grado'],format_func=lambda x:x or 'No consta')
            ing=st.selectbox('Nivel de inglés (escala del dataset)',[None,0,1,2,3],format_func=lambda x:'No consta' if x is None else str(x))
            ci=st.multiselect('Ciudades',ciudades,default=ciudades); jo=st.multiselect('Jornadas',['completa','parcial'],default=['completa','parcial']); mo=st.multiselect('Modalidades',['presencial','hibrido','remoto'],default=['presencial','hibrido','remoto'])
            desconocido=st.checkbox('Salario mínimo sin especificar',value=True); sal=st.number_input('Salario mínimo anual (€)',0,200000,18000,1000)
            if st.form_submit_button('Activar perfil personalizado'):
                st.session_state.perfil=dict(id='U'+uuid4().hex[:12],area=area,skills=sk,experiencia=exp,titulacion=tit,ingles=ing,ciudades=ci,jornadas=jo,modalidades=mo,salario_min=None if desconocido else sal); st.rerun()
    st.subheader('Perfil activo'); st.json(p)
    st.caption('Los perfiles personalizados se mantienen durante la sesión; sus evidencias e informes pueden persistir localmente.')
elif pagina=='Buscar ofertas':
    st.title('Buscador y ranking')
    texto=st.text_input('Puesto, tecnología o ID')
    cols=st.columns(4)
    filtros={k:col.selectbox(label,[None]+sorted({o[k] for o in ofertas}),format_func=lambda x:x or 'Todas') for col,k,label in zip(cols,['area','ciudad','jornada','modalidad'],['Área','Ciudad','Jornada','Modalidad'])}
    sal=st.number_input('Salario mínimo anual (€)',0,200000,0,1000); inc=st.checkbox('Incluir ofertas sin salario publicado',True)
    seleccion=filtrar(ofertas,texto,**filtros,salario=sal,incluir_desconocido=inc)
    st.write(f'{len(seleccion)} ofertas encontradas')
    try:
        model=cargar_modelo((ROOT/'models/mejor_modelo.joblib').stat().st_mtime_ns)
        tabla=ranking(p,seleccion,model)
        if not tabla.empty:
            st.dataframe(tabla,hide_index=True,use_container_width=True,column_config={k:st.column_config.NumberColumn(format='%.4f') for k in ['P alta','P media','P baja']})
            st.caption('Orden: clase alta, media, baja; después probabilidad de clase alta y media. No se ordena por confianza en una clase baja.')
            oid=st.selectbox('Oferta para analizar',tabla.ID.tolist(),format_func=lambda x:f"{x} · {por_id[x]['puesto']}")
            st.session_state.oferta=oid
            st.info('Abre Análisis en el menú lateral para ejecutar el agente sobre esta oferta.')
    except Exception as exc: st.error(f'No se pudo calcular el ranking: {exc}')
elif pagina=='Análisis':
    st.title('Análisis detallado')
    ids=list(por_id); oid=st.selectbox('Oferta',ids,index=ids.index(st.session_state.get('oferta',ids[0])),format_func=lambda x:f"{x} · {por_id[x]['puesto']}")
    o=por_id[oid]; st.json(o,expanded=False)
    if st.button('Ejecutar agente',type='primary'):
        st.session_state.pop('informe',None)
        try:
            from jobmatch.agente import analyze
            with st.spinner('Recuperando evidencias y ejecutando Gemma 3…'):
                r=analyze(p,o)
                out=ROOT/'results/agente'; out.mkdir(parents=True,exist_ok=True)
                (out/f'{datetime.now():%Y%m%d_%H%M%S_%f}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
                st.session_state.informe=r
        except Exception as exc: st.error(f'Análisis detenido: {exc}. Comprueba Ollama, Qdrant y la terminal.')
    r=st.session_state.get('informe')
    if r and (r['perfil_id'],r['oferta_id'])==(p['id'],oid): mostrar(r)
elif pagina=='Historial':
    st.title('Historial de informes')
    paths=sorted((ROOT/'results/agente').glob('*.json'),reverse=True)
    paths=[x for x in paths if not x.name.startswith('error_')]
    if paths:
        path=st.selectbox('Informe',paths,format_func=lambda x:x.name)
        try: mostrar(json.loads(path.read_text(encoding='utf-8')))
        except Exception as exc: st.error(str(exc))
    else: st.info('Todavía no hay informes.')
else:
    st.title('Métricas de Machine Learning')
    path=ROOT/'results/ml/metricas.csv'
    if path.exists():
        df=pd.read_csv(path); st.dataframe(df,hide_index=True); st.bar_chart(df[df['split']=='test'].set_index('modelo')[['accuracy','f1_macro']]); st.caption('Resultados sobre etiquetas sintéticas provisionales.')
    else: st.warning('Ejecuta entrenar_modelos.py para generar las métricas.')
