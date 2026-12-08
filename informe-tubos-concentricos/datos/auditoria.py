#!/usr/bin/env python3
"""Auditoria independiente de los calculos, verificando cada ecuacion a mano
para una condicion (P-50) y revisando consistencia fisica."""
import math, props

# Geometria
Di = 0.010      # interior tubo interno (caliente)
Do = 0.012      # exterior tubo interno = Di anular
Dext = 0.016    # interior tubo externo = Do anular
L = 1.272
k_ac = 15.1
Ai = math.pi*Di*L
Ao = math.pi*Do*L
Af_i = math.pi/4*Di**2
Af_o = math.pi/4*(Dext**2 - Do**2)
Dh = Dext - Do

print("=== GEOMETRIA ===")
print(f"Ai={Ai:.5f} m2  Ao={Ao:.5f} m2  Af_i={Af_i*1e6:.2f} mm2  Af_o={Af_o*1e6:.2f} mm2  Dh={Dh*1000} mm")

# --- Caso P-50 (paralelo, agua fria ~50 g/s) ---
T1,T2 = 44.35, 34.96      # caliente in/out
T3,T4 = 19.01, 23.59      # frio in/out (T3 entrada, T4 salida)
mc = 29.41/1000
mf = 50.30/1000

Tcm = (T1+T2)/2; Tfm=(T3+T4)/2
print(f"\n=== P-50 ===  Tc_mean={Tcm:.2f}  Tf_mean={Tfm:.2f}")
cpc=props.cp(Tcm); cpf=props.cp(Tfm)
muc=props.mu(Tcm); muf=props.mu(Tfm)
kc=props.k(Tcm); kf=props.k(Tfm)
Prc=props.Pr(Tcm); Prf=props.Pr(Tfm)
print(f"cpc={cpc:.0f} cpf={cpf:.0f} muc={muc:.3e} muf={muf:.3e} kc={kc:.4f} kf={kf:.4f} Prc={Prc:.2f} Prf={Prf:.2f}")

# Balances
Qc = mc*cpc*(T1-T2)
Qf = mf*cpf*(T4-T3)
print(f"\nQc = {mc:.5f}*{cpc:.0f}*({T1}-{T2}) = {Qc:.1f} W")
print(f"Qf = {mf:.5f}*{cpf:.0f}*({T4}-{T3}) = {Qf:.1f} W")
print(f"dif balance = {abs(Qc-Qf)/max(Qc,Qf)*100:.1f} %")

# Reynolds interior (velocidad real)
v_i = mc/(props.rho(Tcm)*Af_i)
Re_i = props.rho(Tcm)*v_i*Di/muc
Re_i_alt = 4*mc/(math.pi*Di*muc)
print(f"\nRe_i (v real)={Re_i:.0f}  Re_i (4m/piDmu)={Re_i_alt:.0f}  (deben coincidir)")

# Reynolds anular
v_o = mf/(props.rho(Tfm)*Af_o)
Re_o = props.rho(Tfm)*v_o*Dh/muf
Re_o_alt = mf*Dh/(Af_o*muf)
print(f"Re_o (v real)={Re_o:.0f}  Re_o (mDh/Amu)={Re_o_alt:.0f}")

# Gnielinski
f = (1/(-1.8*math.log10((0/3.7)**1.11 + 6.9/Re_i)))**2
Nu_i = (f/8)*(Re_i-1000)*Prc/(1+12.7*math.sqrt(f/8)*(Prc**(2/3)-1))
hi = Nu_i*kc/Di
print(f"\nf={f:.5f}  Nu_i={Nu_i:.2f}  hi_teo={hi:.0f} W/m2K")

# Anular correlacion
Nu_o = 0.064*Re_o**0.597*Prf**0.469
ho = Nu_o*kf/Dh
print(f"Nu_o={Nu_o:.2f}  ho_teo={ho:.0f} W/m2K")

# U teorico con pared y SIN pared (comparar)
Rp = math.log(Do/Di)/(2*math.pi*k_ac*L)
UA_inv = 1/(hi*Ai) + Rp + 1/(ho*Ao)
UA = 1/UA_inv
U_Ai = UA/Ai
print(f"\nR_i={1/(hi*Ai):.5f}  R_p={Rp:.5f}  R_o={1/(ho*Ao):.5f} K/W")
print(f"UA_teo={UA:.3f} W/K  U_teo(ref Ai)={U_Ai:.0f} W/m2K")
# version simplificada 1/U=1/hi+1/ho
U_simple = 1/(1/hi+1/ho)
print(f"U simplificado (1/hi+1/ho)={U_simple:.0f} W/m2K")

# Temp pared
hio = hi*Di/Do
Tp = Tfm + ho/(hio+ho)*(Tcm-Tfm)
print(f"\nTp={Tp:.2f} C  (entre Tf_mean={Tfm:.2f} y Tc_mean={Tcm:.2f}? {'OK' if Tfm<Tp<Tcm else 'FALLA'})")
hi_e = Qc/(Ai*(Tcm-Tp))
ho_e = Qf/(Ai*(Tp-Tfm))
print(f"hi_exp={hi_e:.0f}  ho_exp={ho_e:.0f} W/m2K")

# DMLT paralelo
dT1=T1-T3; dT2=T2-T4
LMTD=(dT1-dT2)/math.log(dT1/dT2)
Qavg=(Qc+Qf)/2
U_exp=Qavg/(Ai*LMTD)
print(f"\ndT1={dT1:.2f} dT2={dT2:.2f} LMTD={LMTD:.2f}")
print(f"U_exp={U_exp:.0f} W/m2K  (ref Ai)")

# Efectividad
Cc=mc*cpc; Cf=mf*cpf; Cmin=min(Cc,Cf); Cmax=max(Cc,Cf); cr=Cmin/Cmax
Qmax=Cmin*(T1-T3)
print(f"\nCc={Cc:.2f} Cf={Cf:.2f} Cmin={Cmin:.2f} cr={cr:.3f}")
print(f"Qmax={Qmax:.1f}  eps_Q={Qavg/Qmax:.3f}")
NTU=UA/Cmin
eps_ntu=(1-math.exp(-NTU*(1+cr)))/(1+cr)
print(f"NTU={NTU:.3f}  eps_NTU(paralelo)={eps_ntu:.3f}")

print("\n=== CHEQUEOS DE SENTIDO FISICO ===")
print(f"1. Cmin lo da el fluido: {'FRIO' if Cf<Cc else 'CALIENTE'}")
print(f"2. eps_Q < 1 ? {Qavg/Qmax < 1}")
print(f"3. U_exp y U_teo mismo orden? U_exp/U_teo = {U_exp/U_Ai:.2f}")
print(f"4. Re_i turbulento (>4000)? {Re_i>4000}")
