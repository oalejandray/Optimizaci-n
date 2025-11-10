
import random

def busqueda_local(func, inicio, paso=0.1, iteraciones=200, rango=(-10, 10)):
    """Método de Búsqueda Local (1D)."""
    x_actual = inicio
    mejor_x = x_actual
    mejor_valor = func(x_actual)

    hx = [x_actual]
    hy = [mejor_valor]

    for _ in range(iteraciones):
        vecino = x_actual + random.uniform(-paso, paso)
        vecino = max(min(vecino, rango[1]), rango[0])
        valor_vecino = func(vecino)

        if valor_vecino < mejor_valor:
            mejor_x, mejor_valor = vecino, valor_vecino
            x_actual = vecino

        hx.append(x_actual)
        hy.append(func(x_actual))

    return mejor_x, mejor_valor, hx, hy