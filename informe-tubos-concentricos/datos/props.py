"""Propiedades del agua liquida saturada en funcion de la temperatura (C).
Fuente: tablas de Cengel (agua saturada). Interpolacion lineal.
Columnas: T(C), rho(kg/m3), cp(J/kgK), k(W/mK), mu(Pa.s), Pr
"""

# T, rho, cp, k, mu*1e3 (en Pa.s dividimos despues), Pr
_TAB = [
    (10.0, 999.7, 4195.0, 0.5800, 1307e-6, 9.45),
    (15.0, 999.1, 4186.0, 0.5890, 1138e-6, 8.09),
    (20.0, 998.0, 4182.0, 0.5980, 1002e-6, 7.01),
    (25.0, 997.0, 4180.0, 0.6070, 891e-6, 6.14),
    (30.0, 996.0, 4178.0, 0.6150, 798e-6, 5.42),
    (35.0, 994.0, 4178.0, 0.6230, 720e-6, 4.83),
    (40.0, 992.1, 4179.0, 0.6310, 653e-6, 4.32),
    (45.0, 990.1, 4180.0, 0.6370, 596e-6, 3.91),
    (50.0, 988.1, 4181.0, 0.6440, 547e-6, 3.55),
    (55.0, 985.2, 4183.0, 0.6490, 504e-6, 3.25),
    (60.0, 983.3, 4185.0, 0.6540, 467e-6, 2.99),
]


def _interp(T, idx):
    if T <= _TAB[0][0]:
        return _TAB[0][idx]
    if T >= _TAB[-1][0]:
        return _TAB[-1][idx]
    for a, b in zip(_TAB, _TAB[1:]):
        if a[0] <= T <= b[0]:
            frac = (T - a[0]) / (b[0] - a[0])
            return a[idx] + frac * (b[idx] - a[idx])
    return _TAB[-1][idx]


def rho(T): return _interp(T, 1)
def cp(T):  return _interp(T, 2)
def k(T):   return _interp(T, 3)
def mu(T):  return _interp(T, 4)
def Pr(T):  return _interp(T, 5)
