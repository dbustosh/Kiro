#!/usr/bin/env python3
"""Genera fragmentos LaTeX (tablas y datos de pgfplots) desde resultados.json."""
import json

with open('resultados.json') as fh:
    R = json.load(fh)

def num(x, d=2):
    return f"{x:.{d}f}".replace('.', ',')

P = [r for r in R if r['config']=='paralelo']
C = [r for r in R if r['config']=='contraflujo']

out = []

# --- Tabla de datos experimentales (temperaturas y caudales) ---
out.append(r"% ===== TABLA DATOS EXPERIMENTALES =====")
out.append(r"\begin{table}[H]\centering")
out.append(r"\caption{Datos experimentales registrados (temperaturas en \si{\celsius}, caudales en \si{g/s}).}")
out.append(r"\label{tab:datos}")
out.append(r"\footnotesize")
out.append(r"\begin{tabular}{llcccccccccccc}")
out.append(r"\toprule")
out.append(r"Config. & $q_f$ & $\dot m_c$ & $\dot m_f$ & T1 & T2 & T3 & T4 & T5 & T6 & T7 & T8 & T9 & T10 \\")
out.append(r"\midrule")
for r in R:
    cfg = 'Paralelo' if r['config']=='paralelo' else 'Contraf.'
    # recuperar T5..T10 desde COND no esta en json; reconstruimos lo disponible
    row = (f"{cfg} & {r['qf_nom']} & {num(r['hot_gs'],1)} & {num(r['cold_gs'],1)} & "
           f"{num(r['Tc_in'],1)} & {num(r['Tc_out'],1)} & {num(r['Tf_in'],1)} & {num(r['Tf_out'],1)} & "
           f"{num(r['T5'],1)} & {num(r['T6'],1)} & {num(r['T7'],1)} & {num(r['T8'],1)} & "
           f"{num(r['T9'],1)} & {num(r['T10'],1)} \\\\")
    out.append(row)
out.append(r"\bottomrule\end{tabular}\end{table}")
out.append("")

# --- Tabla balances de energia (Punto 2) ---
def tabla_balance(data, cfg):
    o = []
    o.append(r"\begin{table}[H]\centering")
    o.append(rf"\caption{{Balances de energía --- {cfg}.}}")
    o.append(rf"\label{{tab:bal-{cfg[:4].lower()}}}")
    o.append(r"\begin{tabular}{ccccc}")
    o.append(r"\toprule")
    o.append(r"$q_f$ (g/s) & $\dot Q_c$ (W) & $\dot Q_f$ (W) & $\dot Q_{prom}$ (W) & Dif. (\%) \\")
    o.append(r"\midrule")
    for r in data:
        o.append(f"{r['qf_nom']} & {num(r['Qc'],1)} & {num(r['Qf'],1)} & {num(r['Qprom'],1)} & {num(r['dif_bal'],1)} \\\\")
    o.append(r"\bottomrule\end{tabular}\end{table}")
    return "\n".join(o)

out.append(r"% ===== BALANCES =====")
out.append(tabla_balance(P, "Flujo paralelo"))
out.append(tabla_balance(C, "Contraflujo"))
out.append("")

# --- Tabla coeficientes conveccion (Puntos 3 y 4) ---
def tabla_h(data, cfg):
    o = []
    o.append(r"\begin{table}[H]\centering")
    o.append(rf"\caption{{Coeficientes de convección teóricos y experimentales --- {cfg}. "
             r"$h$ en \si{W/(m^2.K)}.}")
    o.append(rf"\label{{tab:h-{cfg[:4].lower()}}}")
    o.append(r"\begin{tabular}{cccccccc}")
    o.append(r"\toprule")
    o.append(r"$q_f$ & $Re_i$ & $Re_o$ & $h_{i,teo}$ & $h_{o,teo}$ & $h_{i,exp}$ & $h_{o,exp}$ & $T_p$ (\si{\celsius}) \\")
    o.append(r"\midrule")
    for r in data:
        o.append(f"{r['qf_nom']} & {num(r['Re_i'],0)} & {num(r['Re_o'],0)} & "
                 f"{num(r['hi_t'],0)} & {num(r['ho_t'],0)} & {num(r['hi_exp'],0)} & {num(r['ho_exp'],0)} & "
                 f"{num(r['Tp'],1)} \\\\")
    o.append(r"\bottomrule\end{tabular}\end{table}")
    return "\n".join(o)

out.append(r"% ===== COEFICIENTES h =====")
out.append(tabla_h(P, "Flujo paralelo"))
out.append(tabla_h(C, "Contraflujo"))
out.append("")

# --- Tabla U (Puntos 5 y 6) ---
def tabla_U(data, cfg):
    o = []
    o.append(r"\begin{table}[H]\centering")
    o.append(rf"\caption{{Coeficiente global $U$ teórico (resistencias) y experimental (DMLT) --- {cfg}. "
             r"$U$ referido a $A_i$, en \si{W/(m^2.K)}.}")
    o.append(rf"\label{{tab:U-{cfg[:4].lower()}}}")
    o.append(r"\begin{tabular}{cccccc}")
    o.append(r"\toprule")
    o.append(r"$q_f$ & $\Delta T_{lm}$ (\si{\celsius}) & $U_{teo}$ & $U_{exp}$ & Dif. (\%) & $UA_{teo}$ (W/K) \\")
    o.append(r"\midrule")
    for r in data:
        dif = abs(r['U_teo']-r['U_exp'])/r['U_exp']*100
        o.append(f"{r['qf_nom']} & {num(r['LMTD'],2)} & {num(r['U_teo'],0)} & {num(r['U_exp'],0)} & "
                 f"{num(dif,1)} & {num(r['UA_teo'],2)} \\\\")
    o.append(r"\bottomrule\end{tabular}\end{table}")
    return "\n".join(o)

out.append(r"% ===== U =====")
out.append(tabla_U(P, "Flujo paralelo"))
out.append(tabla_U(C, "Contraflujo"))
out.append("")

# --- Tabla efectividad (Puntos 7 y 8) ---
def tabla_eps(data, cfg):
    o = []
    o.append(r"\begin{table}[H]\centering")
    o.append(rf"\caption{{Efectividad por $\dot Q/\dot Q_{{\max}}$ y por $\varepsilon$--NTU --- {cfg}.}}")
    o.append(rf"\label{{tab:eps-{cfg[:4].lower()}}}")
    o.append(r"\begin{tabular}{ccccccc}")
    o.append(r"\toprule")
    o.append(r"$q_f$ & $c$ & NTU & $\dot Q_{\max}$ (W) & $\varepsilon_{Q}$ & $\varepsilon_{NTU}$ & Dif. (\%) \\")
    o.append(r"\midrule")
    for r in data:
        dif = abs(r['eps_Q']-r['eps_NTU'])/r['eps_NTU']*100
        o.append(f"{r['qf_nom']} & {num(r['cr'],3)} & {num(r['NTU'],3)} & {num(r['Qmax'],1)} & "
                 f"{num(r['eps_Q'],3)} & {num(r['eps_NTU'],3)} & {num(dif,1)} \\\\")
    o.append(r"\bottomrule\end{tabular}\end{table}")
    return "\n".join(o)

out.append(r"% ===== EFECTIVIDAD =====")
out.append(tabla_eps(P, "Flujo paralelo"))
out.append(tabla_eps(C, "Contraflujo"))

with open('/projects/sandbox/informe/tablas_generadas.tex','w') as fh:
    fh.write("\n".join(out))

print("tablas_generadas.tex escrito.")
print("\nResumen numerico (verificacion):")
for r in R:
    dU = abs(r['U_teo']-r['U_exp'])/r['U_exp']*100
    print(f"  {r['name']:>5} | Qc={r['Qc']:6.1f} Qf={r['Qf']:6.1f} | "
          f"U_teo={r['U_teo']:5.0f} U_exp={r['U_exp']:5.0f} (dif {dU:4.1f}%) | "
          f"epsQ={r['eps_Q']:.3f} epsNTU={r['eps_NTU']:.3f}")
