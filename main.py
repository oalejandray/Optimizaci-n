# main.py

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import csv, random

# Importar módulos propios
from config import PALETTE, TITLE_FONT, SUBT_FONT, BODY_FONT, MONO_FONT, MIU, ALFA, MAX_ITERS_INTERNAL
from utils import crear_funcion, safe_eval
from local import busqueda_local
from fibonacci import fibonacci_search
from armijo import armijo_method
from wolfe import wolfe_method

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# Global histories
histories = {
    "Búsqueda Local": [],
    "Fibonacci": [],
    "Armijo": [],
    "Wolfe": []
}

# -----------------------
# Funciones GUI
# -----------------------

def push_history(method, hx, hy, aux=None, params=None):
    entry = {
        "method": method,
        "hx": hx,
        "hy": hy,
        "aux": aux,
        "params": params
    }
    histories[method].append(entry)

def refresh_history_view():
    tree.delete(*tree.get_children())
    
    # Configurar encabezados
    method = hist_method_var.get()
    is_2d = method in ("Armijo", "Wolfe")
    
    cols = ("sesion","iter","x","y","f(x,y)") if is_2d else ("sesion","iter","x","f(x)")
    tree["columns"] = cols
    tree["show"] = "headings"

    tree.heading("sesion", text="Sesión")
    tree.heading("iter", text="Iteración")
    tree.heading("x", text="x")
    
    if is_2d:
        tree.heading("y", text="y")
        tree.heading("f(x,y)", text="f(x,y)")
    else:
        tree.heading("f(x)", text="f(x)")
    
    # Se utiliza la estructura existente para mostrar solo (x, f(x)) o (x, y, f(x,y))
    
    if hist_accum_var.get():
        sesion_idx = 0
        for method in histories:
            for entry in histories[method]:
                sesion_idx += 1
                hx, hy = entry["hx"], entry["hy"]
                is_2d_entry = method in ("Armijo", "Wolfe")
                max_show = min(len(hx), 1000)
                for i in range(max_show):
                    if is_2d_entry:
                        # Nota: Asume que el aux para 2D contiene data_table y que tiene un campo 'f(x,y)'
                        fxy = entry['aux'][i]['f(x,y)'] if 'aux' in entry and len(entry['aux']) > i and 'f(x,y)' in entry['aux'][i] else 'N/A'
                        tree.insert("", "end", values=(f"{sesion_idx} - {method}", i, f"{hx[i]:.6f}", f"{hy[i]:.6f}", f"{fxy:.6f}"))
                    else:
                        tree.insert("", "end", values=(f"{sesion_idx} - {method}", i, f"{hx[i]:.6f}", f"{hy[i]:.6f}"))
    else:
        method = hist_method_var.get()
        if method not in histories or len(histories[method]) == 0:
            return
        
        is_2d_entry = method in ("Armijo", "Wolfe")
        
        for idx, entry in enumerate(histories[method], start=1):
            hx, hy = entry["hx"], entry["hy"]
            max_show = min(len(hx), 1000)
            for i in range(max_show):
                if is_2d_entry:
                    fxy = entry['aux'][i]['f(x,y)'] if 'aux' in entry and len(entry['aux']) > i and 'f(x,y)' in entry['aux'][i] else 'N/A'
                    tree.insert("", "end", values=(f"Sesión {idx}", i, f"{hx[i]:.6f}", f"{hy[i]:.6f}", f"{fxy:.6f}"))
                else:
                    tree.insert("", "end", values=(f"Sesión {idx}", i, f"{hx[i]:.6f}", f"{hy[i]:.6f}"))


def export_hist_csv():
    
    initialfile = "historial.csv"
    file_path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=initialfile,
                                             filetypes=[("CSV files","*.csv"),("All files","*.*")])
    if not file_path:
        return
    rows = []
    header = ["session","method","iter","x","y","f(x,y)"]

    if hist_accum_var.get():
        sesion_idx = 0
        for method in histories:
            is_2d = method in ("Armijo", "Wolfe")
            for entry in histories[method]:
                sesion_idx += 1
                hx, hy = entry["hx"], entry["hy"]
                for i, (xx, yy) in enumerate(zip(hx, hy)):
                    fxy = entry['aux'][i]['f(x,y)'] if is_2d and 'aux' in entry and len(entry['aux']) > i and 'f(x,y)' in entry['aux'][i] else ''
                    rows.append([sesion_idx, method, i, xx, yy, fxy])
    else:
        method = hist_method_var.get()
        if method not in histories:
            messagebox.showinfo("Exportar CSV", "No hay historial para exportar.")
            return
        is_2d = method in ("Armijo", "Wolfe")
        for idx, entry in enumerate(histories[method], start=1):
            hx, hy = entry["hx"], entry["hy"]
            for i, (xx, yy) in enumerate(zip(hx, hy)):
                fxy = entry['aux'][i]['f(x,y)'] if is_2d and 'aux' in entry and len(entry['aux']) > i and 'f(x,y)' in entry['aux'][i] else ''
                rows.append([idx, method, i, xx, yy, fxy])
                
    
    try:
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
        messagebox.showinfo("Exportar CSV", f"Historial guardado en:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Error exportando CSV", str(e))

def show_iter_table_popup(data, method_name):    
    popup = tk.Toplevel(root)
    popup.title(f"Detalles de Iteración - {method_name}")
    popup.geometry("900x450")
    popup.configure(bg=PALETTE["bg_top"])
    
    # Estilo del Treeview para que se vea mejor
    style = ttk.Style()
    # Mapear el estilo de fondo/texto
    style.configure("Custom.Treeview", 
                    background=PALETTE["panel_bg"], 
                    foreground=PALETTE["text"], 
                    rowheight=25, 
                    fieldbackground=PALETTE["panel_bg"])
    style.map('Custom.Treeview', background=[('selected', PALETTE["rose_gold"])])
    style.configure("Custom.Treeview.Heading", 
                    font=("Montserrat", 10, "bold"), 
                    background=PALETTE["bg_top"], 
                    foreground=PALETTE["accent"])

    title_label = tk.Label(popup, text=f"Pasos Detallados de {method_name} (f(x, y))", 
                           font=TITLE_FONT, fg=PALETTE["accent"], bg=PALETTE["bg_top"])
    title_label.pack(pady=(10, 5))

    tree_frame = tk.Frame(popup, bg=PALETTE["panel_bg"])
    tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
    cols = ("Iter", "x_k", "y_k", "f(x,y)", "NormaGrad", "Paso_t", "x_k+1", "y_k+1")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings", style="Custom.Treeview")
    
    widths = [50, 110, 110, 110, 110, 80, 110, 110]
    for c, w in zip(cols, widths):
        tree.heading(c, text=c)
        tree.column(c, anchor="center", width=w)
    
    # Rellenar la tabla
    for row in data:
        tree.insert("", "end", values=(
            row["iter"], 
            f'{row["x"]:.6f}', 
            f'{row["y"]:.6f}', 
            f'{row["f(x,y)"]:.6f}', 
            f'{row["grad_norm"]:.6f}', 
            f'{row["paso_t"]:.6f}',
            f'{row["x_siguiente"]:.6f}', 
            f'{row["y_siguiente"]:.6f}'
        ))
    
    tree.pack(side="left", fill="both", expand=True)
    tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    tree_scroll.pack(side="right", fill="y")
    
    # Asegurar que el pop-up se quede en el foco
    popup.transient(root)
    popup.grab_set()
    root.wait_window(popup)

def on_run():
    res_text.delete("1.0", tk.END)
    ax.clear()
    ax.set_facecolor("#FFF6F6")
    ax.title.set_color(PALETTE["accent"])
    expr = entry_func.get().strip()
    if not expr:
        messagebox.showwarning("Atención", "Ingrese una función.")
        return
    try:
        a = float(entry_a.get()); b = float(entry_b.get())
        if a >= b:
            raise ValueError
    except:
        messagebox.showerror("Rango inválido", "Ingrese valores numéricos para a < b.")
        return

    method = method_var.get()
    f = crear_funcion(expr)
    try:
        if method == "Búsqueda Local":
            it = int(entry_iters.get())
            x0 = random.uniform(a, b)
            mejor_x, mejor_val, hx, hy = busqueda_local(f, x0, iteraciones=it, rango=(a, b))
            push_history("Búsqueda Local", hx, hy, aux=None, params={"inicio": x0, "iter": it, "rango": (a,b)})
            res_text.insert(tk.END, f"--- BÚSQUEDA LOCAL ---\n")
            res_text.insert(tk.END, f"Punto inicial: {x0:.6f}\nMejor x: {mejor_x:.6f}\nf(x): {mejor_val:.6f}\n")
            # plot
            xs = np.linspace(a, b, 800)
            ys = [safe_eval(f, xv) for xv in xs]
            ax.plot(xs, ys, color=PALETTE["accent"], linewidth=1.6)
            ax.scatter(hx, hy, color=PALETTE["rose_gold"], s=26, label="Pasos")
            ax.scatter([mejor_x], [mejor_val], color="white", edgecolors=PALETTE["rose_gold"], s=120, zorder=5)
            ax.set_title("Búsqueda Local")
            
        elif method == "Fibonacci":
            err_pct = float(entry_fib_err.get())
            error = err_pct / 100.0
            x_opt, f_opt, hist = fibonacci_search(f, a, b, error)
            # prepare hx, hy for plotting from hist dict (x1 and x2)
            hx = hist["x1"] + hist["x2"]
            hy = [f(x) for x in hist["x1"]] + [f(x) for x in hist["x2"]]
            push_history("Fibonacci", hx, hy, aux=hist, params={"error_pct": err_pct, "rango": (a,b)})
            res_text.insert(tk.END, f"--- FIBONACCI ---\n")
            res_text.insert(tk.END, f"Error: {err_pct}%\nIntervalo final ≈ [{hist['a'][-1]:.6f}, {hist['b'][-1]:.6f}]\n")
            res_text.insert(tk.END, f"x óptimo ≈ {x_opt:.6f}\nf(x) ≈ {f_opt:.6f}\n")
            xs = np.linspace(a, b, 800)
            ys = [safe_eval(f, xv) for xv in xs]
            ax.plot(xs, ys, color=PALETTE["accent"], linewidth=1.6)
            ax.scatter(hx, hy, color="#EAAFAF", s=22, label="Puntos Fibonacci")
            ax.scatter([x_opt], [f_opt], color="white", edgecolors=PALETTE["rose_gold"], s=120, zorder=5)
            ax.set_title("Fibonacci")
            
        elif method == "Armijo":
            # Obtener el punto inicial (x0, y0)
            x0 = float(entry_init_point_x.get())
            y0 = float(entry_init_point_y.get())
            x0_vec = np.array([x0, y0])
            
            x_opt_vec, y_opt, hx, hy, data_table = armijo_method(f, x0_vec, miu=MIU, alfa=ALFA, iteraciones=MAX_ITERS_INTERNAL)
            
            push_history("Armijo", hx, hy, aux=data_table, params={"inicio": (x0, y0), "miu": MIU, "alfa": ALFA, "iter": len(hx)})
            
            # 1. Mostrar SÓLO el resumen en la ventana principal
            res_text.insert(tk.END, f"--- ARMIJO (ITER: {len(data_table)}) ---\n")
            res_text.insert(tk.END, f"Inicio: ({x0:.4f}, {y0:.4f})\n")
            res_text.insert(tk.END, f"x_opt ≈ {x_opt_vec[0]:.6f}, y_opt ≈ {x_opt_vec[1]:.6f}\n")
            res_text.insert(tk.END, f"f(x,y) ≈ {y_opt:.6f}\n")
            
            # 2. Plotear el rastro (x, y)
            ax.scatter(hx, hy, color=PALETTE["rose_gold"], s=26, label="Pasos (x, y)")
            ax.scatter([x_opt_vec[0]], [x_opt_vec[1]], color="white", edgecolors=PALETTE["rose_gold"], s=120, zorder=5)
            ax.set_title("Armijo (Rastro X vs Y)")
            ax.set_xlabel("Coordenada X (Rastro)", color=PALETTE["text"])
            ax.set_ylabel("Coordenada Y (Rastro)", color=PALETTE["text"])

            # 3. Abrir la tabla detallada en pop-up
            show_iter_table_popup(data_table, "Armijo")
            
            
            
        elif method == "Wolfe":
            # Obtener el punto inicial (x0, y0)
            x0 = float(entry_init_point_x.get())
            y0 = float(entry_init_point_y.get())
            x0_vec = np.array([x0, y0])
            
            x_opt_vec, y_opt, hx, hy, data_table = wolfe_method(f, x0_vec, miu=MIU, alfa=ALFA, iteraciones=MAX_ITERS_INTERNAL)
            
            push_history("Wolfe", hx, hy, aux=data_table, params={"inicio": (x0, y0), "miu": MIU, "alfa": ALFA, "iter": len(hx)})
            
            # 1. Mostrar SÓLO el resumen en la ventana principal
            res_text.insert(tk.END, f"--- WOLFE (ITER: {len(data_table)}) ---\n")
            res_text.insert(tk.END, f"Inicio: ({x0:.4f}, {y0:.4f})\n")
            res_text.insert(tk.END, f"x_opt ≈ {x_opt_vec[0]:.6f}, y_opt ≈ {x_opt_vec[1]:.6f}\n")
            res_text.insert(tk.END, f"f(x,y) ≈ {y_opt:.6f}\n")

           # 2. Plotear el rastro (x, y)
            ax.scatter(hx, hy, color=PALETTE["rose_gold"], s=26, label="Pasos (x, y)")
            ax.scatter([x_opt_vec[0]], [x_opt_vec[1]], color="white", edgecolors=PALETTE["rose_gold"], s=120, zorder=5)
            ax.set_title("Wolfe (Rastro X vs Y)")
            ax.set_xlabel("Coordenada X (Rastro)", color=PALETTE["text"])
            ax.set_ylabel("Coordenada Y (Rastro)", color=PALETTE["text"])

            # 3. Abrir la tabla detallada en pop-up
            show_iter_table_popup(data_table, "Wolfe")
            
            
        else:
            return

        
        if method not in ("Armijo", "Wolfe"):
            ax.set_xlabel("x", color=PALETTE["text"])
            ax.set_ylabel("f(x)", color=PALETTE["text"])
            
        for spine in ax.spines.values():
            spine.set_color(PALETTE["rose_gold"])
        ax.tick_params(colors=PALETTE["text"])
        legend = ax.legend(facecolor=PALETTE["panel_bg"], edgecolor=PALETTE["rose_gold"])
        for text in legend.get_texts():
            text.set_color(PALETTE["text"])
        ax.grid(alpha=0.25)
        canvas.draw()
    except Exception as e:
        messagebox.showerror("Error al ejecutar", str(e))

def on_method_change(event=None):
    method = method_var.get()
    
    # Ocultar todos los frames específicos de parámetros
    iter_frame.pack_forget()
    fib_frame.pack_forget()
    init_point_frame.pack_forget()
         
    # Mostrar el frame/frames relevante(s) y ajustar el texto de ayuda
    if method == "Búsqueda Local":
        range_frame.pack(pady=8) # Mostrar rango
        iter_frame.pack(pady=4)
        help_sub.config(text="Función en x:")
    elif method == "Fibonacci":
        range_frame.pack(pady=8) # Mostrar rango
        fib_frame.pack(pady=4)
        help_sub.config(text="Función en x:")
    elif method in ("Armijo", "Wolfe"):
        # range_frame.pack_forget() 
        range_frame.pack_forget()
        init_point_frame.pack(pady=4)
        help_sub.config(text="Función en x, y: ")

def on_hist_method_change(event=None):
    refresh_history_view()


# -----------------------
# GUIA principal
# -----------------------
root = tk.Tk()
root.title("Optimizador")
root.geometry("1000x760")

bg_top = tk.Frame(root, bg=PALETTE["bg_top"])
bg_top.place(relx=0, rely=0, relwidth=1, relheight=1)

# Notebook
notebook = ttk.Notebook(root)
notebook.place(relx=0.02, rely=0.02, relwidth=0.96, relheight=0.96)

# ---------- Tab: Optimización ----------
tab_opt = tk.Frame(notebook, bg=PALETTE["bg_bottom"])
notebook.add(tab_opt, text="Optimización")


left_panel = tk.Frame(tab_opt, bg=PALETTE["panel_bg"], bd=0)
left_panel.place(relx=0.02, rely=0.03, relwidth=0.34, relheight=0.94)
left_panel.config(highlightthickness=1, highlightbackground=PALETTE["rose_gold"])

title_label = tk.Label(left_panel, text="Comparador de Métodos", font=TITLE_FONT, fg=PALETTE["accent"], bg=PALETTE["panel_bg"])
title_label.pack(pady=(12,6))

# Frame para el input de la función 
func_frame = tk.Frame(left_panel, bg=PALETTE["panel_bg"])
func_frame.pack(pady=(0,8))
help_sub = tk.Label(func_frame, text="Función en x:", font=SUBT_FONT, fg=PALETTE["text"], bg=PALETTE["panel_bg"])
help_sub.pack()

entry_func = tk.Entry(func_frame, font=BODY_FONT, width=28, bd=1, relief="flat", highlightthickness=1, 
                       highlightbackground=PALETTE["rose_gold"], highlightcolor=PALETTE["accent"])
entry_func.pack(padx=12, ipady=3)
entry_func.insert(0, "")
func_frame.pack(pady=(0, 12)) 

range_frame = tk.Frame(left_panel, bg=PALETTE["panel_bg"])
range_frame.pack(pady=8)
tk.Label(range_frame, text="a:", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).grid(row=0, column=0, padx=6)
entry_a = tk.Entry(range_frame, width=8, justify="center", font=BODY_FONT)
entry_a.grid(row=0, column=1)
entry_a.insert(0, "")
tk.Label(range_frame, text="  b:", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).grid(row=0, column=2, padx=6)
entry_b = tk.Entry(range_frame, width=8, justify="center", font=BODY_FONT)
entry_b.grid(row=0, column=3)
entry_b.insert(0, "")

tk.Label(left_panel, text="Método:", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).pack(pady=(8,4))
method_var = tk.StringVar(value="Búsqueda Local")
method_cb = ttk.Combobox(left_panel, textvariable=method_var, state="readonly",
                             values=["Búsqueda Local", "Fibonacci", "Armijo", "Wolfe"], width=22)
method_cb.pack()


params_frame = tk.Frame(left_panel, bg=PALETTE["panel_bg"])
params_frame.pack(pady=10)


iter_frame = tk.Frame(params_frame, bg=PALETTE["panel_bg"])
tk.Label(iter_frame, text="Iteraciones:", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).pack(side="left")
entry_iters = tk.Entry(iter_frame, width=8, justify="center", font=BODY_FONT)
entry_iters.insert(0, "")
entry_iters.pack(side="left", padx=6)
iter_frame.pack(pady=4) 


fib_frame = tk.Frame(params_frame, bg=PALETTE["panel_bg"])
tk.Label(fib_frame, text="Error (%)", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).pack(side="left")
entry_fib_err = tk.Entry(fib_frame, width=8, justify="center", font=BODY_FONT)
entry_fib_err.insert(0, "")
entry_fib_err.pack(side="left", padx=6)
fib_frame.pack(pady=4) 
fib_frame.pack_forget() 


init_point_frame = tk.Frame(params_frame, bg=PALETTE["panel_bg"])
tk.Label(init_point_frame, text="Punto Inicial (x0):", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).grid(row=0, column=0, padx=6)
entry_init_point_x = tk.Entry(init_point_frame, width=8, justify="center", font=BODY_FONT)
entry_init_point_x.grid(row=0, column=1)
entry_init_point_x.insert(0, "") 

tk.Label(init_point_frame, text=" (y0):", font=BODY_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["text"]).grid(row=0, column=2, padx=6)
entry_init_point_y = tk.Entry(init_point_frame, width=8, justify="center", font=BODY_FONT)
entry_init_point_y.grid(row=0, column=3)
entry_init_point_y.insert(0, "") 

init_point_frame.pack(pady=4)
init_point_frame.pack_forget() # Ocultar por defecto


btn_frame = tk.Frame(left_panel, bg=PALETTE["panel_bg"])
btn_frame.pack(pady=8)
run_btn = tk.Button(btn_frame, text="Ejecutar", bg=PALETTE["accent"], fg="white", font=("Montserrat",11,"bold"))
run_btn.pack(side="left", padx=6)


res_frame = tk.Frame(left_panel, bg=PALETTE["panel_bg"])
res_frame.pack(fill="x", padx=12, pady=(8,12))
lbl_res = tk.Label(res_frame, text="Resultados", font=SUBT_FONT, bg=PALETTE["panel_bg"], fg=PALETTE["accent"])
lbl_res.pack(anchor="w", pady=(6,0), padx=6)
res_text = tk.Text(res_frame, height=8, font=MONO_FONT, bd=0)
res_text.pack(fill="x", padx=6, pady=6)


right_panel = tk.Frame(tab_opt, bg=PALETTE["panel_bg"], bd=0)
right_panel.place(relx=0.38, rely=0.03, relwidth=0.60, relheight=0.94)
right_panel.config(highlightthickness=1, highlightbackground=PALETTE["rose_gold"])

fig = Figure(figsize=(6.5,5), dpi=100)
ax = fig.add_subplot(111)
fig.patch.set_facecolor(PALETTE["bg_top"])
ax.set_facecolor("#FFF6F6")  

canvas = FigureCanvasTkAgg(fig, master=right_panel)
canvas_widget = canvas.get_tk_widget()
canvas_widget.pack(fill="both", expand=True, padx=12, pady=12)
toolbar = NavigationToolbar2Tk(canvas, right_panel)
toolbar.update()
toolbar.pack()

# ---------- Tab: Historial ----------
tab_hist = tk.Frame(notebook, bg=PALETTE["bg_bottom"])
notebook.add(tab_hist, text="Historial")

hist_ctrl = tk.Frame(tab_hist, bg=PALETTE["bg_bottom"])
hist_ctrl.pack(fill="x", pady=8)
tk.Label(hist_ctrl, text="Historial de:", bg=PALETTE["bg_bottom"], fg=PALETTE["text"], font=BODY_FONT).pack(side="left", padx=8)
hist_method_var = tk.StringVar(value="Búsqueda Local")
hist_method_cb = ttk.Combobox(hist_ctrl, textvariable=hist_method_var, state="readonly",
                              values=["Búsqueda Local","Fibonacci","Armijo","Wolfe"], width=18)
hist_method_cb.pack(side="left", padx=6)
hist_accum_var = tk.BooleanVar(value=False)
hist_accum_chk = tk.Checkbutton(hist_ctrl, text="Mostrar acumulado", variable=hist_accum_var,
                                 bg=PALETTE["bg_bottom"], fg=PALETTE["text"], font=BODY_FONT)
hist_accum_chk.pack(side="left", padx=8)
btn_refresh_hist = tk.Button(hist_ctrl, text="Actualizar", bg=PALETTE["accent"], fg="white",
                              command=lambda: refresh_history_view())
btn_refresh_hist.pack(side="left", padx=6)
btn_export_csv = tk.Button(hist_ctrl, text="Exportar", bg=PALETTE["rose_gold"], fg="white",
                            command=lambda: export_hist_csv())
btn_export_csv.pack(side="left", padx=6)


tree_frame = tk.Frame(tab_hist, bg=PALETTE["panel_bg"])
tree_frame.pack(fill="both", expand=True, padx=18, pady=12)

# Inicializar Treeview
tree = ttk.Treeview(tree_frame, show="headings")
tree.pack(side="left", fill="both", expand=True)
tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=tree_scroll.set)
tree_scroll.pack(side="right", fill="y")

# ---------- Tab: Guía ----------
tab_guide = tk.Frame(notebook, bg=PALETTE["bg_bottom"])
notebook.add(tab_guide, text="Guía rápida")
guide_txt = tk.Text(tab_guide, wrap="word", font=BODY_FONT)
guide_txt.pack(fill="both", expand=True, padx=18, pady=18)
# TEXTO DE LA GUÍA
guide_content = """Guía rápida — Notación y uso

1. Sintaxis de Funciones

Para ingresar la función objetivo en el campo superior, debes usar la variable "x" para 1D (Búsqueda Local/Fibonacci) y "x", "y" para 2D (Armijo/Wolfe). Las funciones matemáticas se deben escribir utilizando la sintaxis de Python/NumPy.

*Sintaxis Aceptada:
    *Potencia: Utiliza ** para exponentes (ej: x**2).
    *Funciones Básicas (Math):Puedes usar directamente sin(), cos(), tan(), exp(), log(), sqrt(), abs().
    *Funciones de NumPy: Para funciones más complejas o vectores, usa el prefijo np. (ej: np.sin(x)).

*Ejemplos Válidos:
    * 1D: tan(x) - tanh(x)
    * 2D: (x - 2)**2 + (y - 1)**2

2. Parámetros de los Métodos

Los parámetros requeridos cambian automáticamente según el método seleccionado.

* Rango [a, b]: Define el intervalo de la gráfica y la zona donde se espera que se encuentre el mínimo.
* Iteraciones (Búsqueda Local): Número de pasos que tomará el algoritmo de Búsqueda Local.
* Error (%) (Fibonacci):Porcentaje de precisión deseado para el intervalo final (ej: 1 → intervalo final es 1% del inicial).

  2.1. Armijo y Wolfe (Optimización Basada en Gradiente)

Para estos métodos, solo necesitas el punto de partida:

* Punto Inicial (x0, y0): Es el valor de las coordenadas donde comenzará la optimización.
    * Nota: La parada del algoritmo es automática y está controlada por la condición de Wolfe/Armijo sobre la magnitud del gradiente.

3. Configuración y Salida

* Historial: La pestaña "Historial" permite ver y exportar a CSV los pasos principales de cada ejecución.
* **Detalle (Armijo/Wolfe):** Los pasos detallados de la iteración se muestran en una **ventana emergente** separada.
"""
# FIN DEl TEXTO DE LA GUÍA
guide_txt.insert("1.0", guide_content)
guide_txt.config(state="disabled")

# bind run button
run_btn.config(command=on_run)

# Vincular la función de control de la UI al Combobox
method_cb.bind("<<ComboboxSelected>>", on_method_change)
hist_method_cb.bind("<<ComboboxSelected>>", on_hist_method_change)


# inicializar la vista de parámetros al inicio
on_method_change()
refresh_history_view()

# Start the app
root.mainloop()