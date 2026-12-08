"""Superficie 3D de la optimización de pesos.

Lee el resumen generado por:
    python control_de_trafico.py --config configs/prueba_pesos.yaml --experiment grid

El CSV está en la carpeta configurada como Output_csv, con el nombre
`resumen_optimizacion_pesos.csv` y columnas w1, w2, espera_media_global.
"""

import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import cm

RESUMEN = os.path.join('output', 'csv', 'pesos', 'multi',
                       'resumen_optimizacion_pesos.csv')

if len(sys.argv) > 1:
    RESUMEN = sys.argv[1]

df = pd.read_csv(RESUMEN)
METRICA = 'espera_media_global'

min_z = df[METRICA].min()
max_z = df[METRICA].max()
promedio_z = df[METRICA].mean()

fila_min = df[df[METRICA] == min_z].iloc[0]
fila_max = df[df[METRICA] == max_z].iloc[0]

print("=" * 40)
print("PUNTO MÍNIMO:")
print(f"  w1 = {fila_min['w1']}, w2 = {fila_min['w2']} -> Espera: {min_z:.3f}")
print("PUNTO MÁXIMO:")
print(f"  w1 = {fila_max['w1']}, w2 = {fila_max['w2']} -> Espera: {max_z:.3f}")
print(f"PROMEDIO TOTAL de espera global: {promedio_z:.3f}")
print("=" * 40)

x_datos = df['w1'].values
y_datos = df['w2'].values
z_datos = df[METRICA].values

puntos_x = len(np.unique(x_datos))
puntos_y = len(np.unique(y_datos))

X = x_datos.reshape(puntos_x, puntos_y)
Y = y_datos.reshape(puntos_x, puntos_y)
Z = z_datos.reshape(puntos_x, puntos_y)

fig = plt.figure(figsize=(11, 8))
ax = fig.add_subplot(111, projection='3d')

superficie = ax.plot_surface(
    X, Y, Z,
    cmap=cm.jet,
    edgecolor='black',
    linewidth=0.3,
    rstride=1, cstride=1,
    shade=True,
)

ax.scatter(fila_min['w1'], fila_min['w2'], min_z, color='lime', s=180,
           edgecolor='black', label=f'Mínimo ({min_z:.1f})', zorder=10)
ax.scatter(fila_max['w1'], fila_max['w2'], max_z, color='red', s=180,
           edgecolor='black', label=f'Máximo ({max_z:.1f})', zorder=10)

ax.set_xlabel('w1')
ax.set_ylabel('w2')
ax.set_zlabel('Espera Media Global')
ax.set_title(f'Análisis de Espera (Promedio Total: {promedio_z:.2f})',
             fontsize=12, pad=20)
ax.legend(loc='upper left')
ax.view_init(elev=25, azim=-55)

cbar = fig.colorbar(superficie, ax=ax, shrink=0.6, aspect=12, pad=0.1)
cbar.set_label('Tiempo de Espera')

plt.show()
