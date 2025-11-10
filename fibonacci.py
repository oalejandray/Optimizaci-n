from utils import fibonacci_numbers

def fibonacci_search(func, a, b, error):
    """Método de Búsqueda de Fibonacci."""
    
    # Determinar N por el error
    fib = [1, 1]
    while 1 / fib[-1] > error:
        fib.append(fib[-1] + fib[-2])
    n = len(fib) - 1

    k = n
    x1 = a + (fib[k - 2] / fib[k]) * (b - a)
    x2 = a + (fib[k - 1] / fib[k]) * (b - a)
    f1, f2 = func(x1), func(x2)

    history_x1, history_x2, history_a, history_b = [x1], [x2], [a], [b]

    for i in range(1, k - 1):
        if f1 > f2:
            a = x1
            x1, f1 = x2, f2
            x2 = a + (fib[k - i - 1] / fib[k - i]) * (b - a)
            f2 = func(x2)
        else:
            b = x2
            x2, f2 = x1, f1
            x1 = a + (fib[k - i - 2] / fib[k - i]) * (b - a)
            f1 = func(x1)

        history_x1.append(x1)
        history_x2.append(x2)
        history_a.append(a)
        history_b.append(b)

    x_opt = 0.5 * (a + b)
    f_opt = func(x_opt)
    return x_opt, f_opt, {"x1": history_x1, "x2": history_x2, "a": history_a, "b": history_b}