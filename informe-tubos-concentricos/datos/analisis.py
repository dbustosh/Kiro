#!/usr/bin/env python3
"""Analisis completo del intercambiador de tubos concentricos H102E.
Resuelve los 8 puntos de la seccion 6 de la guia para las 8 condiciones
experimentales (2 configuraciones x 4 caudales).
"""
import math
import props

# ----------------------------------------------------------------------
# GEOMETRIA DEL MODULO H102E (Guia, seccion 3.1)
# Tubo interno (acero inox): D_ext = 12 mm, espesor = 1 mm  -> D_int = 10 mm
# Tubo externo (acrilico):   D_ext = 22 mm, espesor = 3 mm  -> D_int = 16 mm
# Longitud total: 4 x 31.8 cm = 1.272 m
# ----------------------------------------------------------------------
Di_int_tubo = 0.010    # diametro interior del tubo interno (flujo caliente)
Do_ext_tubo = 0.012    # diametro exterior del tubo interno = Di anular (Figura 3)
Do_int_ext  = 0.016    # diametro interior del tubo externo = Do anular
L = 1.272              # longitud total de transferencia
k_acero = 15.1         # W/mK, acero inoxidable AISI 304 (Cengel)

# Areas de transferencia
Ai = math.pi * Di_int_tubo * L     # area interior (con Di del tubo interno)
Ao = math.pi * Do_ext_tubo * L     # area exterior (con Do del tubo interno)
# Area de flujo
A_flow_i = math.pi/4 * Di_int_tubo**2
A_flow_o = math.pi/4 * (Do_int_ext**2 - Do_ext_tubo**2)
# Diametro hidraulico anular (Ec. 2.8)
Dh = Do_int_ext - Do_ext_tubo
# Rugosidad (tubo liso)
eps = 0.0

# ----------------------------------------------------------------------
# DATOS EXPERIMENTALES (muestra estable para cada condicion)
# T1 hot in, T2 hot out, T3 cold out, T4 cold in, T5..T10, cold/hot flow (g/s)
# T9,T10 anotados manualmente por el estudiante.
# ----------------------------------------------------------------------
# tupla: (nombre, config, qf_nom, T1,T2,T3,T4,T5,T6,T7,T8,T9,T10, cold_gs, hot_gs)
COND = [
    # PARALELO
    ("P-10","paralelo",10, 44.96,39.76,19.33,32.59, 43.53,23.23,41.40,26.58, 30.7,40.3, 8.76,30.84),
    ("P-25","paralelo",25, 45.28,38.83,22.09,30.60, 44.02,23.70,41.88,27.02, 27.5,39.2, 25.05,31.97),
    ("P-40","paralelo",40, 45.31,36.89,22.07,26.92, 44.39,24.12,42.27,27.44, 26.3,38.5, 42.59,30.60),
    ("P-50","paralelo",50, 44.35,34.96,19.01,23.59, 45.07,24.75,42.97,28.01, 23.4,36.9, 50.30,29.41),
    # CONTRAFLUJO  (T3=cold out, T4=cold in; en contraflujo frio entra por el otro extremo)
    ("C-50","contraflujo",50, 44.27,34.95,19.67,24.35, 45.50,25.22,43.40,28.52, 21.6,37.5, 48.25,29.44),
    ("C-40","contraflujo",40, 44.98,35.85,18.50,25.03, 45.70,25.45,43.63,28.70, 20.2,37.9, 39.71,28.90),
    ("C-25","contraflujo",25, 45.20,37.40,19.34,28.41, 45.73,25.48,43.66,28.81, 21.3,39.3, 23.41,27.88),
    ("C-10","contraflujo",10, 45.20,39.17,18.93,32.94, 45.80,25.50,43.73,28.85, 23.7,40.7, 9.91,27.27),
]

def darcy_haaland(Re, eps_D):
    """Factor de friccion de Darcy, Ec. 2.6 (Haaland explicita)."""
    if Re < 2300:
        return 64.0 / Re
    inv = -1.8 * math.log10((eps_D/3.7)**1.11 + 6.9/Re)
    return 1.0 / inv**2

def nusselt_gnielinski(Re, Pr, f):
    """Ec. 2.4 Petukhov-Gnielinski."""
    return (f/8.0)*(Re-1000.0)*Pr / (1.0 + 12.7*math.sqrt(f/8.0)*(Pr**(2.0/3.0)-1.0))

def dmlt(dT1, dT2):
    if abs(dT1-dT2) < 1e-9:
        return dT1
    return (dT1 - dT2) / math.log(dT1/dT2)

results = []
for (name,config,qf_nom,T1,T2,T3,T4,T5,T6,T7,T8,T9,T10,cold_gs,hot_gs) in COND:
    # --- Flujos masicos (kg/s)
    mc = hot_gs/1000.0     # agua caliente (tubo interno)
    mf = cold_gs/1000.0    # agua fria (anular)

    # --- Temperaturas medias de cada fluido
    # Caliente: entra T1, sale T2.
    # Frio: fisicamente T3 es la temp mas baja (entrada) y T4 la mas alta (salida),
    # confirmado por la secuencia creciente T3<T6<T8<T9<T4. El rotulo del .DAT
    # (T3 "cold out", T4 "cold return") esta invertido respecto a la fisica.
    Tc_in, Tc_out = T1, T2
    Tf_in, Tf_out = T3, T4
    Tc_mean = 0.5*(Tc_in + Tc_out)
    Tf_mean = 0.5*(Tf_in + Tf_out)

    # --- Propiedades a la temperatura media
    cpc = props.cp(Tc_mean); cpf = props.cp(Tf_mean)
    muc = props.mu(Tc_mean); muf = props.mu(Tf_mean)
    kc  = props.k(Tc_mean);  kf  = props.k(Tf_mean)
    Prc = props.Pr(Tc_mean); Prf = props.Pr(Tf_mean)
    rhoc= props.rho(Tc_mean);rhof= props.rho(Tf_mean)

    # --- PUNTO 2: balances de energia
    Qc = mc*cpc*(Tc_in - Tc_out)      # calor cedido por caliente
    Qf = mf*cpf*(Tf_out - Tf_in)      # calor ganado por fria
    Qprom = 0.5*(Qc+Qf)
    dif_bal = abs(Qc-Qf)/max(Qc,Qf)*100

    # --- PUNTO 3: coeficientes teoricos
    # h_i interior (tubo interno, flujo caliente) - Gnielinski
    Re_i = 4*mc/(math.pi*Di_int_tubo*muc)
    f_i  = darcy_haaland(Re_i, eps/Di_int_tubo)
    Nu_i = nusselt_gnielinski(Re_i, Prc, f_i) if Re_i>=3000 else 3.66
    hi_t = Nu_i*kc/Di_int_tubo
    # h_o exterior (anular, flujo frio) - correlacion H102E (Ec. 2.7)
    Re_o = rhof*(mf/(rhof*A_flow_o))*Dh/muf   # = mf*Dh/(A_flow_o*muf)
    Re_o = mf*Dh/(A_flow_o*muf)
    Nu_o = 0.064*Re_o**0.597*Prf**0.469
    ho_t = Nu_o*kf/Dh

    # --- PUNTO 5: U teorico (resistencias, Ec. 2.2 con pared)
    Rpared = math.log(Do_ext_tubo/Di_int_tubo)/(2*math.pi*k_acero*L)
    UA_inv = 1.0/(hi_t*Ai) + Rpared + 1.0/(ho_t*Ao)
    UA_teo = 1.0/UA_inv
    U_teo  = UA_teo/Ai     # referido a Ai

    # --- Temperatura de pared (Ec. 2.11) con h teoricos
    hio = hi_t*Di_int_tubo/Do_ext_tubo
    Tp = Tf_mean + ho_t/(hio+ho_t)*(Tc_mean - Tf_mean)

    # --- PUNTO 4: coeficientes experimentales (Ec. 2.8, 2.9)
    hi_exp = Qc/(Ai*(Tc_mean - Tp))
    ho_exp = Qf/(Ai*(Tp - Tf_mean))

    # --- PUNTO 6: U experimental por DMLT (Ec. 2.13, 2.14)
    if config=="paralelo":
        dT1 = Tc_in - Tf_in       # mismo extremo (entrada)
        dT2 = Tc_out - Tf_out
    else:  # contraflujo
        dT1 = Tc_in - Tf_out
        dT2 = Tc_out - Tf_in
    LMTD = dmlt(dT1, dT2)
    U_exp = Qprom/(Ai*LMTD)
    UA_exp = U_exp*Ai

    # --- PUNTO 7: efectividad por Q/Qmax (Ec. 2.15,2.16)
    Cc = mc*cpc; Cf = mf*cpf
    Cmin = min(Cc,Cf); Cmax = max(Cc,Cf)
    cr = Cmin/Cmax
    Qmax = Cmin*(Tc_in - Tf_in)
    eps_Q = Qprom/Qmax

    # --- PUNTO 8: efectividad por NTU (Ec. 2.19,2.21,2.22) usando UA teorico
    NTU = UA_teo/Cmin
    if config=="paralelo":
        eps_NTU = (1-math.exp(-NTU*(1+cr)))/(1+cr)
    else:
        if abs(cr-1)<1e-6:
            eps_NTU = NTU/(1+NTU)
        else:
            eps_NTU = (1-math.exp(-NTU*(1-cr)))/(1-cr*math.exp(-NTU*(1-cr)))
    # tambien con UA experimental
    NTU_exp = UA_exp/Cmin
    if config=="paralelo":
        eps_NTU_exp = (1-math.exp(-NTU_exp*(1+cr)))/(1+cr)
    else:
        if abs(cr-1)<1e-6:
            eps_NTU_exp = NTU_exp/(1+NTU_exp)
        else:
            eps_NTU_exp = (1-math.exp(-NTU_exp*(1-cr)))/(1-cr*math.exp(-NTU_exp*(1-cr)))

    results.append(dict(
        name=name, config=config, qf_nom=qf_nom, cold_gs=cold_gs, hot_gs=hot_gs,
        Tc_in=Tc_in,Tc_out=Tc_out,Tf_in=Tf_in,Tf_out=Tf_out,
        T5=T5,T6=T6,T7=T7,T8=T8,T9=T9,T10=T10,
        Tc_mean=Tc_mean,Tf_mean=Tf_mean,
        Qc=Qc,Qf=Qf,Qprom=Qprom,dif_bal=dif_bal,
        Re_i=Re_i,f_i=f_i,Nu_i=Nu_i,hi_t=hi_t,Prc=Prc,
        Re_o=Re_o,Nu_o=Nu_o,ho_t=ho_t,Prf=Prf,
        U_teo=U_teo,UA_teo=UA_teo,Rpared=Rpared,
        Tp=Tp,hi_exp=hi_exp,ho_exp=ho_exp,
        dT1=dT1,dT2=dT2,LMTD=LMTD,U_exp=U_exp,UA_exp=UA_exp,
        Cc=Cc,Cf=Cf,Cmin=Cmin,Cmax=Cmax,cr=cr,Qmax=Qmax,
        eps_Q=eps_Q,NTU=NTU,eps_NTU=eps_NTU,NTU_exp=NTU_exp,eps_NTU_exp=eps_NTU_exp,
    ))

# ----------------------------------------------------------------------
# IMPRESION
# ----------------------------------------------------------------------
print("="*70)
print("GEOMETRIA")
print(f" Di_int(caliente)={Di_int_tubo*1000:.1f} mm  Do_tubo_int={Do_ext_tubo*1000:.1f} mm  Do_int_ext={Do_int_ext*1000:.1f} mm")
print(f" L={L} m   Ai={Ai*1e4:.2f} cm2  Ao={Ao*1e4:.2f} cm2  Dh={Dh*1000:.1f} mm")
print(f" A_flujo_int={A_flow_i*1e6:.2f} mm2  A_flujo_anular={A_flow_o*1e6:.2f} mm2")
print(f" R_pared={math.log(Do_ext_tubo/Di_int_tubo)/(2*math.pi*k_acero*L):.3e} K/W")
print("="*70)

hdr = ("cond","qf","Qc","Qf","%dif","hi_t","ho_t","hi_e","ho_e","U_teo","U_exp","eQ","eNTU")
print(f"{hdr[0]:>6}{hdr[1]:>5}{hdr[2]:>7}{hdr[3]:>7}{hdr[4]:>6}"
      f"{hdr[5]:>7}{hdr[6]:>7}{hdr[7]:>7}{hdr[8]:>7}{hdr[9]:>7}{hdr[10]:>7}{hdr[11]:>6}{hdr[12]:>6}")
for r in results:
    print(f"{r['name']:>6}{r['qf_nom']:>5}{r['Qc']:>7.1f}{r['Qf']:>7.1f}{r['dif_bal']:>6.1f}"
          f"{r['hi_t']:>7.0f}{r['ho_t']:>7.0f}{r['hi_exp']:>7.0f}{r['ho_exp']:>7.0f}"
          f"{r['U_teo']:>7.0f}{r['U_exp']:>7.0f}{r['eps_Q']:>6.3f}{r['eps_NTU']:>6.3f}")

print("\nDETALLE Reynolds / NTU / c:")
print(f"{'cond':>6}{'Re_i':>8}{'Re_o':>8}{'Nu_i':>7}{'Nu_o':>7}{'c':>6}{'NTU':>6}{'LMTD':>7}{'Qmax':>7}")
for r in results:
    print(f"{r['name']:>6}{r['Re_i']:>8.0f}{r['Re_o']:>8.0f}{r['Nu_i']:>7.1f}{r['Nu_o']:>7.1f}"
          f"{r['cr']:>6.3f}{r['NTU']:>6.3f}{r['LMTD']:>7.2f}{r['Qmax']:>7.1f}")


# ----------------------------------------------------------------------
# VOLCADO para el informe: perfiles de temperatura y tablas completas
# ----------------------------------------------------------------------
print("\n" + "="*70)
print("PERFILES DE TEMPERATURA (posicion normalizada 0..1 a lo largo de As)")
print("="*70)
# Posiciones aproximadas de termopares a lo largo del intercambiador (4 modulos).
# Caliente (interno): T1(ent)=0, T5=0.25, T7=0.5, [T?]=0.75, T2(sal)=1.0
# Frio (anular):      secuencia espacial segun configuracion.
for r in results:
    print(f"\n{r['name']} ({r['config']}, qf={r['qf_nom']} g/s):")
    print(f"  Caliente in/out: {r['Tc_in']:.2f} -> {r['Tc_out']:.2f}")
    print(f"  Frio in/out:     {r['Tf_in']:.2f} -> {r['Tf_out']:.2f}")
    print(f"  dT1={r['dT1']:.2f}  dT2={r['dT2']:.2f}  LMTD={r['LMTD']:.2f}")

print("\n" + "="*70)
print("TABLA MAESTRA (todos los valores para el informe)")
print("="*70)
import json
cols = ['name','config','qf_nom','cold_gs','hot_gs','Tc_in','Tc_out','Tf_in','Tf_out',
        'Tc_mean','Tf_mean','Qc','Qf','Qprom','dif_bal','Re_i','Re_o','f_i','Nu_i','Nu_o',
        'hi_t','ho_t','hi_exp','ho_exp','U_teo','U_exp','UA_teo','UA_exp','Rpared','Tp',
        'dT1','dT2','LMTD','Cc','Cf','Cmin','Cmax','cr','Qmax','eps_Q','NTU','eps_NTU',
        'NTU_exp','eps_NTU_exp','Prc','Prf']
with open('resultados.json','w') as fh:
    json.dump(results, fh, indent=1)
print("Guardado resultados.json con", len(results), "condiciones y", len(cols), "variables c/u")
