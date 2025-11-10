import numpy as np
from utils import gradiente_numerico
from config import MIU, ALFA, MAX_ITERS_INTERNAL

def armijo_method(func, x0_vec, miu=MIU, alfa=ALFA, iteraciones=MAX_ITERS_INTERNAL):
    """Método de Máximo Descenso con Búsqueda de Línea de Armijo
    ."""
    x_actual = x0_vec.copy()
    hx, hy = [x_actual[0]], [x_actual[1]] # Para plotear
    data_table = []
    
    for k in range(iteraciones):
        fx_actual = func(x_actual[0], x_actual[1])
        grad = gradiente_numerico(func, x_actual)
        d = -grad
        
        if np.linalg.norm(grad) < 1e-6: 
            break
            
        t = 1.0
        
        while True:
            x_try = x_actual + t * d
            fx_try = func(x_try[0], x_try[1])
            
            # Condición de Armijo: f(x_k + t*d) <= f(x_k) + miu * t * g^T * d
            if fx_try <= fx_actual + miu * t * np.dot(grad, d):
                break
                
            t *= alfa
            if t < 1e-12:
                break

        x_nuevo = x_actual + t * d
        
        data_table.append({
            "iter": k + 1,
            "x": x_actual[0],
            "y": x_actual[1],
            "f(x,y)": fx_actual,
            "grad_norm": np.linalg.norm(grad),
            "paso_t": t,
            "x_siguiente": x_nuevo[0],
            "y_siguiente": x_nuevo[1]
        })
        
        x_actual = x_nuevo
        hx.append(x_actual[0]); hy.append(x_actual[1])
        
    return x_actual, func(x_actual[0], x_actual[1]), hx, hy, data_table