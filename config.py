# config.py

# -----------------------
# Paleta y tipografías
# -----------------------
PALETTE = {
    "bg_top": "#FADADD",       # rosa pálido
    "bg_bottom": "#F0F0F0",    # gris claro
    "accent": "#B76E79",       # rosa empolvado (textos/accent)
    "rose_gold": "#C8A8A1",    # oro rosa (marcadores/bordes)
    "panel_bg": "#FFFFFF",     # paneles / tarjetas
    "text": "#4A4A4A"          # gris oscuro suave
}

TITLE_FONT = ("Playfair Display", 16, "bold")
SUBT_FONT = ("Lora", 11)
BODY_FONT = ("Montserrat", 10)
MONO_FONT = ("Consolas", 10)

# Armijo/Wolfe constantes
MIU = 0.6
ALFA = 0.8

# Parámetro de iteración fijo para Armijo/Wolfe
MAX_ITERS_INTERNAL = 500