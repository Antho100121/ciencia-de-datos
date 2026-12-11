from collections import deque
import numpy as np

def psi(ref,actual):
    ref=np.clip(np.asarray(ref,dtype=float),.0001,None)
    actual=np.clip(np.asarray(actual,dtype=float),.0001,None)
    return float(np.sum((actual-ref)*np.log(actual/ref)))

def proporciones(datos,ref,nombre):
    if nombre=='trip_distance':
        valores=np.asarray([v[nombre] for v in datos if v.get(nombre) is not None],dtype=float)
        counts=np.histogram(valores,[-np.inf]+ref['cortes']+[np.inf])[0]
        return counts/counts.sum() if counts.sum() else np.zeros(len(counts))
    cats=ref['categorias']
    counts=[sum(str(v.get(nombre))==c for v in datos) for c in cats]
    counts.append(len(datos)-sum(counts))
    return np.asarray(counts)/max(len(datos),1)

class Monitor:
    def __init__(self,referencia,ventana=300):
        self.referencia=referencia
        self.ventana=ventana
        self.valores=deque(maxlen=ventana)
    def registrar(self,entrada):self.valores.append(entrada)
    def estado(self):
        valores={n:round(psi(r['proporciones'],proporciones(list(self.valores),r,n)),4)
            for n,r in self.referencia.get('features',{}).items()} if self.valores else {}
        return {'viajes_en_ventana':len(self.valores),'psi':valores,'umbral':self.referencia.get('umbral',.25),
            'alerta':len(self.valores)==self.ventana and any(v>self.referencia.get('umbral',.25) for v in valores.values())}
