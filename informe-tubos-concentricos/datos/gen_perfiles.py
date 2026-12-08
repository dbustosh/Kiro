#!/usr/bin/env python3
"""Genera coordenadas pgfplots de los perfiles de temperatura.

Posicion normalizada x in [0,1] a lo largo del intercambiador (4 modulos).
Termopares intermedios T5..T8 se ubican entre modulos. Mapeo fisico:
 - Caliente (tubo interno): T1 entrada (x=0) ... T2 salida (x=1).
   Lecturas calientes intermedias ~ T5, T7 (valores altos ~41-45).
 - Frio (anular): segun la secuencia de temperaturas frias (T3,T6,T8,T9,T4/T10).

Para las figuras basta un perfil representativo por configuracion. Se usa el
caudal de agua fria de 50 g/s (mayor transferencia) y 10 g/s (contraste).
"""
import json
with open('resultados.json') as fh:
    R = json.load(fh)

def getcond(name):
    return next(r for r in R if r['name']==name)

def fmt(pairs):
    return " ".join(f"({x:.3f},{y:.3f})" for x,y in pairs)

# Posiciones de termopares a lo largo de L (normalizadas).
# El modulo tiene 4 intercambiadores en serie; T5-T10 estan entre modulos.
# Caliente: x = 0, 0.25, 0.5, 0.75, 1.0
# Usamos T1, T5, T7, (interp), T2 como puntos calientes.
# Frio: segun config.

# Asignacion fisica de termopares (por rango de temperatura):
#   Lado caliente (tubo interno): T1(in), T5, T7, T10, T2(out)
#   Lado frio (anular):           T3(in), T6, T8, T9,  T4(out)
# Posiciones normalizadas de los 5 puntos a lo largo de L: 0, 0.25, 0.5, 0.75, 1.0

def perfil_paralelo(r):
    cal = [(0.0, r['Tc_in']), (0.25, r['T5']), (0.5, r['T7']), (0.75, r['T10']), (1.0, r['Tc_out'])]
    # En paralelo el frio entra por el mismo extremo que el caliente (x=0) y sale en x=1
    fri = [(0.0, r['Tf_in']), (0.25, r['T6']), (0.5, r['T8']), (0.75, r['T9']), (1.0, r['Tf_out'])]
    return cal, fri

def perfil_contraflujo(r):
    cal = [(0.0, r['Tc_in']), (0.25, r['T5']), (0.5, r['T7']), (0.75, r['T10']), (1.0, r['Tc_out'])]
    # En contraflujo el frio entra por el extremo opuesto (x=1) y sale por x=0.
    # Entrada T3 (mas frio) en x=1 ; salida T4 (mas caliente) en x=0.
    fri = [(1.0, r['Tf_in']), (0.75, r['T6']), (0.5, r['T8']), (0.25, r['T9']), (0.0, r['Tf_out'])]
    fri = sorted(fri)
    return cal, fri

blocks = []
def emit(label, cal, fri):
    blocks.append(f"% --- {label} ---")
    blocks.append(f"\\def\\{label}cal{{{fmt(cal)}}}")
    blocks.append(f"\\def\\{label}fri{{{fmt(fri)}}}")

cal,fri = perfil_paralelo(getcond('P-50')); emit('Pcincuenta', cal, fri)
cal,fri = perfil_paralelo(getcond('P-10')); emit('Pdiez', cal, fri)
cal,fri = perfil_contraflujo(getcond('C-50')); emit('Ccincuenta', cal, fri)
cal,fri = perfil_contraflujo(getcond('C-10')); emit('Cdiez', cal, fri)

with open('/projects/sandbox/informe/perfiles_generados.tex','w') as fh:
    fh.write("\n".join(blocks)+"\n")
print("perfiles_generados.tex escrito.")
for b in blocks:
    print(b)
