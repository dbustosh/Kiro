# Informe de laboratorio — Intercambiador de tubos concéntricos (H102E)

Fundamentos de Transferencia de Calor (2017262) — Universidad Nacional de Colombia.

## Archivos

| Archivo | Descripción |
|---|---|
| `informe.tex` | Documento principal LaTeX. |
| `tablas_generadas.tex` | Tablas de resultados (se incluye con `\input`). |
| `perfiles_generados.tex` | Coordenadas de los perfiles de temperatura (se incluye con `\input`). |
| `datos/H102E.dat` | Datos crudos del sistema de adquisición. |
| `datos/props.py` | Propiedades del agua (interpolación de tablas). |
| `datos/analisis.py` | Motor de cálculo: resuelve los 8 puntos del análisis. |
| `datos/gen_tablas.py` | Genera `tablas_generadas.tex` desde `resultados.json`. |
| `datos/gen_perfiles.py` | Genera `perfiles_generados.tex`. |
| `datos/resultados.json` | Resultados numéricos de las 8 condiciones. |

## Compilar

Los tres `.tex` deben estar en la misma carpeta. Con `informe.tex` como principal:

```bash
pdflatex informe.tex
pdflatex informe.tex   # segunda pasada para índice y referencias
```

Requiere `pgfplots`, `siunitx`, `babel` (español), `booktabs`.
En Overleaf: subir los tres `.tex`, fijar `informe.tex` como documento principal y compilar con pdfLaTeX.

## Reproducir los cálculos

```bash
cd datos
python3 analisis.py     # recalcula y escribe resultados.json
python3 gen_tablas.py    # regenera tablas_generadas.tex
python3 gen_perfiles.py  # regenera perfiles_generados.tex
```

Solo requiere Python 3 (biblioteca estándar; sin dependencias externas).

## Supuestos clave

- **Nomenclatura de termopares:** el `.DAT` rotula el lado frío como "T3 cold out / T4 cold
  return", pero el análisis físico (secuencia creciente T3 < T6 < T8 < T9 < T4) indica que
  **T3 es la entrada del agua fría y T4 la salida**. Los cálculos usan esta interpretación.
- **Caudales:** se emplean los valores reales medidos por los rotámetros
  (≈ 10, 25, 40, 50 g/s), no los nominales 40/30/20/10 g/s de la guía.
- **Propiedades del agua** evaluadas a la temperatura media de cada fluido.

## Pendiente antes de entregar

Reemplazar los marcadores `[Nombre Apellido] --- [Número de documento]` de la portada
(`informe.tex`) con los integrantes reales del grupo.
