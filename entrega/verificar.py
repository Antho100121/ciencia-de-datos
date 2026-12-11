import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO=Path(__file__).resolve().parents[1]
EVID=REPO/'entrega/evidencia'
EVID.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('MLFLOW_TRACKING_URI','http://127.0.0.1:5050')
os.environ.update(MPLBACKEND='Agg', OMP_NUM_THREADS='2', OPENBLAS_NUM_THREADS='2', MKL_NUM_THREADS='2', PYTHONUTF8='1')

def command(folder, args, label=None):
    folder=REPO/'laboratorios'/folder
    name=(label or str(folder.relative_to(REPO))+'_'+'_'.join(args)).replace('/','_').replace('\\','_').replace(':','_')
    start=time.monotonic()
    result=subprocess.run([sys.executable,*args],cwd=folder,env=os.environ,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',timeout=1200)
    (EVID/(name+'.log')).write_text(result.stdout,encoding='utf-8')
    bad=bool(re.search(r'(?:Paso|Etapa|TODO) \d+: revisa',result.stdout))
    entry=dict(label=name,exit_code=result.returncode,seconds=round(time.monotonic()-start,2),checks_ok=not bad)
    print(json.dumps(entry),flush=True)
    return entry

def notebook(path):
    import nbformat
    from nbclient import NotebookClient
    os.environ['MPLBACKEND']='module://matplotlib_inline.backend_inline'
    path=REPO/path
    name=path.relative_to(REPO).as_posix().replace('/','_')
    start=time.monotonic()
    nb=nbformat.read(path,as_version=4)
    try:
        NotebookClient(nb,timeout=1200,kernel_name=os.environ.get('LAB_KERNEL','python3'),resources={'metadata':{'path':str(path.parent)}}).execute()
        code=0
        (EVID/(name+'.error.log')).unlink(missing_ok=True)
    except Exception as exc:
        code=1
        (EVID/(name+'.error.log')).write_text(str(exc),encoding='utf-8')
    nbformat.write(nb,path)
    output='\n'.join(str(o.get('text',o.get('data',{}).get('text/plain',''))) for c in nb.cells for o in c.get('outputs',[]))
    (EVID/(name+'.log')).write_text(output,encoding='utf-8')
    entry=dict(label=name,exit_code=code,seconds=round(time.monotonic()-start,2),checks_ok=not bool(re.search(r'(?:Paso|Etapa|TODO) \d+: revisa',output)))
    print(json.dumps(entry),flush=True)
    return entry

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'scripts'
    if mode not in ('scripts','hotel','notebooks'): raise SystemExit('Usa scripts, hotel o notebooks')
    entries=[]
    report_path=EVID/f'verificacion_{mode}.json'
    anteriores={e['label']:e for e in json.loads(report_path.read_text())} if report_path.exists() else {}
    if mode=='hotel':
        for script in ['cargar.py','entrenar.py','registrar.py','puntuar_semana.py','monitorear.py','comprobar.py']:
            args=[script]+(['2017-08-07'] if script=='puntuar_semana.py' else [])
            entry=command('semana-15-sesion-02/starter',args)
            entries.append(entry)
            if entry['exit_code']: break
        entries.append(command('semana-15-sesion-02/starter',['-m','pytest','-q']))
    elif mode=='notebooks':
        for p in sorted((REPO/'laboratorios').rglob('*.ipynb')):
            if '/starter/' not in p.as_posix(): continue
            week=int(p.relative_to(REPO/'laboratorios').parts[0][7:9])
            if week<8: continue
            if len(sys.argv)>2 and sys.argv[2]=='--failed':
                old=anteriores.get(p.relative_to(REPO).as_posix().replace('/','_'))
                if old and old['exit_code']==0 and old['checks_ok']:continue
            elif len(sys.argv)>2 and sys.argv[2] not in p.as_posix(): continue
            entries.append(notebook(p.relative_to(REPO)))
    elif mode=='scripts':
        plan=[
        ('semana-09-sesion-02/starter',['ejercicio1_fuga.py']),
        ('semana-09-sesion-02/starter',['ejercicio2_pipeline.py']),
        ('semana-12-sesion-01/starter/ejercicio1',['entrenar.py']),
        ('semana-12-sesion-01/starter/ejercicio1',['predecir_lote.py']),
        ('semana-12-sesion-01/starter/ejercicio1',['-m','pytest','-q']),
        ('semana-12-sesion-01/starter/ejercicio2',['entrenar_fraude.py']),
        ('semana-12-sesion-01/starter/ejercicio2',['puntuar_pagos.py']),
        ('semana-12-sesion-01/starter/ejercicio2',['comprobar.py']),
        ('semana-12-sesion-01/starter/ejercicio2',['-m','pytest','-q']),
        ('semana-12-sesion-02/starter/ejercicio1',['entrenar.py']),
        ('semana-12-sesion-02/starter/ejercicio1',['-m','pytest','-q']),
        ('semana-12-sesion-02/starter/ejercicio2',['entrenar_fraude.py']),
        ('semana-12-sesion-02/starter/ejercicio2',['comprobar.py']),
        ('semana-12-sesion-02/starter/ejercicio2',['-m','pytest','-q']),
        ('semana-13-sesion-01/starter/ejercicio1',['registrar_modelo.py','32']),
        ('semana-13-sesion-01/starter/ejercicio1',['registrar_modelo.py','64']),
        ('semana-13-sesion-01/starter/ejercicio1',['registrar_modelo.py','8']),
        ('semana-13-sesion-01/starter/ejercicio1',['promover.py','2']),
        ('semana-13-sesion-01/starter/ejercicio1',['versiones.py']),
        ('semana-13-sesion-01/starter/ejercicio1',['-m','pytest','-q']),
        ('semana-13-sesion-01/starter/ejercicio2',['ciclo_fraude.py']),
        ('semana-13-sesion-01/starter/ejercicio2',['comprobar.py']),
        ('semana-13-sesion-02/starter/ejercicio1',['entrenar.py']),
        ('semana-13-sesion-02/starter/ejercicio1',['simular_noviembre.py']),
        ('semana-13-sesion-02/starter/ejercicio1',['desempeno.py']),
        ('semana-13-sesion-02/starter/ejercicio1',['-m','pytest','-q']),
        ('semana-13-sesion-02/starter/ejercicio2',['monitoreo_fraude.py']),
        ('semana-13-sesion-02/starter/ejercicio2',['comprobar.py']),
        ('semana-14-sesion-01/starter/ejercicio2',['entrenar.py']),
        ('semana-14-sesion-01/starter/ejercicio2',['comprobar.py']),
        ('semana-14-sesion-01/starter/ejercicio2',['simular_semanas.py']),
        ('semana-14-sesion-02/starter/ejercicio1',['graficos_tarifa.py']),
        ('semana-14-sesion-02/starter/ejercicio2',['costos_fraude.py']),
        ('semana-14-sesion-02/starter/ejercicio2',['comprobar.py']),
        ('semana-15-sesion-01/starter/ejercicio1',['criterio_retirada.py']),
        ('semana-15-sesion-01/starter/ejercicio2',['criterio_fraude.py']),
        ('semana-15-sesion-01/starter/ejercicio2',['comprobar.py'])]
        for folder,args in plan:
            name=('laboratorios/'+folder+'_'+'_'.join(args)).replace('/','_').replace('\\','_').replace(':','_')
            old=anteriores.get(name)
            if '--failed' in sys.argv and old and old['exit_code']==0 and old['checks_ok']:continue
            entries.append(command(folder,args))
    anteriores.update({e['label']:e for e in entries})
    entries=list(anteriores.values())
    report_path.write_text(json.dumps(entries,indent=2),encoding='utf-8')
    raise SystemExit(any(e['exit_code'] or not e['checks_ok'] for e in entries))
