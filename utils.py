# utils.py

import numpy as np
import math

def crear_funcion(expresion):
    """Crea la función f(x, y) a partir de una expresión de cadena."""
    def f(x, y=None):
        entorno = {"x": x, "y": y, "np": np}
        for nombre in dir(math):
            if not nombre.startswith("_"):
                entorno[nombre] = getattr(math, nombre)
        
        # Evalúa la expresión
        try:
            return eval(expresion, entorno)
        except NameError:
             # Si 'y' no está definido en el entorno de llamada (ej. busqueda_local),
             # intenta evaluar solo con 'x' si 'y' no está en la expresión.
             if y is None and 'y' not in expresion:
                 return eval(expresion, {"x": x, "np": np, **entorno})
             raise

    return f

def safe_eval(f, x, y=None):
    """Evalúa la función de forma segura, manejando errores."""
    try:
        if y is not None:
            return f(x, y)
        return f(x)
    except Exception:
        return np.nan

def gradiente_numerico(f, x_vec, h=1e-6):
    """Calcula el gradiente (vector de derivadas parciales) numéricamente."""
    n = len(x_vec)
    grad = np.zeros(n)
    
    # Derivada parcial respecto a x
    x_plus_h = np.array([x_vec[0] + h, x_vec[1]])
    x_minus_h = np.array([x_vec[0] - h, x_vec[1]])
    grad[0] = (f(x_plus_h[0], x_plus_h[1]) - f(x_minus_h[0], x_minus_h[1])) / (2 * h)

    # Derivada parcial respecto a y
    y_plus_h = np.array([x_vec[0], x_vec[1] + h])
    y_minus_h = np.array([x_vec[0], x_vec[1] - h])
    grad[1] = (f(y_plus_h[0], y_plus_h[1]) - f(y_minus_h[0], y_minus_h[1])) / (2 * h)
        
    return grad

def fibonacci_numbers(n):
    """Genera la secuencia de Fibonacci hasta el índice n."""
    fib = [1, 1]
    while len(fib) <= n:
        fib.append(fib[-1] + fib[-2])
    return fib