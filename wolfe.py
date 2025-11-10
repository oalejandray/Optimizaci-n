import numpy as np
from utils import gradiente_numerico
from config import MIU, ALFA, MAX_ITERS_INTERNAL

def wolfe_method(func, x0_vec, miu=MIU, alfa=ALFA, iteraciones=MAX_ITERS_INTERNAL):
    """Método de Máximo Descenso con Búsqueda de Línea de Wolfe."""
    c1, c2 = miu, alfa
    x_actual = x0_vec.copy()
    hx, hy = [x_actual[0]], [x_actual[1]]
    data_table = []
    
    for k in range(iteraciones):
        fx_actual = func(x_actual[0], x_actual[1])
        grad = gradiente_numerico(func, x_actual)
        d = -grad
        
        if np.linalg.norm(grad) < 1e-6:
            break
            
        t = 1.0
        
        # Búsqueda de t que satisfaga ambas condiciones de Wolfe
        for _ in range(60): 
            x_try = x_actual + t * d
            fx_try = func(x_try[0], x_try[1])
            grad_try = gradiente_numerico(func, x_try)
            
            # Condición 1 (Suficiente descenso / Armijo)
            cond1 = fx_try <= fx_actual + c1 * t * np.dot(grad, d)
            
            # Condición 2 (Curvatura)
            cond2 = np.dot(grad_try, d) >= c2 * np.dot(grad, d)
            
            if cond1 and cond2:
                break
            t *= 0.5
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