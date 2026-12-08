#!/usr/bin/env python3
"""Genera los bloques de coordenadas pgfplots para TODAS las graficas del informe,
ordenados por caudal masico de agua fria (ascendente) para cada configuracion."""
import json
with open('resultados.json') as fh:
    R = json.load(fh)

P = sorted([r for r in R if r['config']=='paralelo'], key=lambda r: r['cold_gs'])
C = sorted([r for r in R if r['config']=='contraflujo'], key=lambda r: r['cold_gs'])

def coords(data, xkey, ykey, xs=1.0, ys=1.0):
    return " ".join(f"({r[xkey]*xs:.3f},{r[ykey]*ys:.4f})" for r in data)

lines = []
def emit(name, s):
    lines.append(f"\\def\\{name}{{{s}}}")

# ---- Q vs mf (Qc y Qf) ----
emit("PQcvsmf", coords(P,'cold_gs','Qc'))
emit("PQfvsmf", coords(P,'cold_gs','Qf'))
emit("CQcvsmf", coords(C,'cold_gs','Qc'))
emit("CQfvsmf", coords(C,'cold_gs','Qf'))

# ---- U teorico y experimental vs mf ----
emit("PUteovsmf", coords(P,'cold_gs','U_teo'))
emit("PUexpvsmf", coords(P,'cold_gs','U_exp'))
emit("CUteovsmf", coords(C,'cold_gs','U_teo'))
emit("CUexpvsmf", coords(C,'cold_gs','U_exp'))

# ---- NTU vs mf ----
emit("PNTUvsmf", coords(P,'cold_gs','NTU'))
emit("CNTUvsmf", coords(C,'cold_gs','NTU'))

# ---- efectividad vs mf (Q/Qmax y NTU) ----
emit("PepsQvsmf", coords(P,'cold_gs','eps_Q'))
emit("PepsNvsmf", coords(P,'cold_gs','eps_NTU'))
emit("CepsQvsmf", coords(C,'cold_gs','eps_Q'))
emit("CepsNvsmf", coords(C,'cold_gs','eps_NTU'))

# ---- h teoricos vs mf ----
emit("Phivsmf", coords(P,'cold_gs','hi_t'))
emit("Phovsmf", coords(P,'cold_gs','ho_t'))
emit("Chivsmf", coords(C,'cold_gs','hi_t'))
emit("Chovsmf", coords(C,'cold_gs','ho_t'))

# ---- perfiles de temperatura (x/L, T) ----
x = [0.0,0.25,0.5,0.75,1.0]
def perfil(r, config):
    cal = [r['Tc_in'], r['T5'], r['T7'], r['T10'], r['Tc_out']]
    if config=='paralelo':
        fri = [r['Tf_in'], r['T6'], r['T8'], r['T9'], r['Tf_out']]
    else:
        fri = [r['Tf_out'], r['T9'], r['T8'], r['T6'], r['Tf_in']]
    return cal, fri

def perfil_endpoints(r, config):
    """Solo entrada/salida: lineas limpias."""
    cal = [(0.0,r['Tc_in']),(1.0,r['Tc_out'])]
    if config=='paralelo':
        fri = [(0.0,r['Tf_in']),(1.0,r['Tf_out'])]
    else:
        fri = [(0.0,r['Tf_out']),(1.0,r['Tf_in'])]
    return cal, fri

def fmt(pairs):
    return " ".join(f"({a:.3f},{b:.3f})" for a,b in pairs)

def fmt_profile(vals):
    return " ".join(f"({xi:.3f},{v:.3f})" for xi,v in zip(x,vals))

# Perfiles endpoints (lineas) + marcadores intermedios (dispersos)
for r in P:
    tag = f"P{int(round(r['cold_gs']))}"
    cal,fri = perfil_endpoints(r,'paralelo')
    emit(f"{tag}calL", fmt(cal)); emit(f"{tag}friL", fmt(fri))
    calp,frip = perfil(r,'paralelo')
    emit(f"{tag}calM", fmt_profile(calp)); emit(f"{tag}friM", fmt_profile(frip))
for r in C:
    tag = f"C{int(round(r['cold_gs']))}"
    cal,fri = perfil_endpoints(r,'contraflujo')
    emit(f"{tag}calL", fmt(cal)); emit(f"{tag}friL", fmt(fri))
    calp,frip = perfil(r,'contraflujo')
    emit(f"{tag}calM", fmt_profile(calp)); emit(f"{tag}friM", fmt_profile(frip))

with open('/projects/sandbox/informe_v2/datos_graficas.tex','w') as fh:
    fh.write("\n".join(lines)+"\n")
print("datos_graficas.tex escrito con", len(lines), "definiciones.")

# tambien imprimir los caudales ordenados para rotular
print("\nParalelo (mf asc):", [round(r['cold_gs'],1) for r in P])
print("Contraflujo (mf asc):", [round(r['cold_gs'],1) for r in C])
for r in P:
    print(f"  P mf={r['cold_gs']:.1f}: Qc={r['Qc']:.0f} Qf={r['Qf']:.0f} Uteo={r['U_teo']:.0f} Uexp={r['U_exp']:.0f} NTU={r['NTU']:.3f} epsQ={r['eps_Q']:.3f} epsN={r['eps_NTU']:.3f}")
for r in C:
    print(f"  C mf={r['cold_gs']:.1f}: Qc={r['Qc']:.0f} Qf={r['Qf']:.0f} Uteo={r['U_teo']:.0f} Uexp={r['U_exp']:.0f} NTU={r['NTU']:.3f} epsQ={r['eps_Q']:.3f} epsN={r['eps_NTU']:.3f}")
