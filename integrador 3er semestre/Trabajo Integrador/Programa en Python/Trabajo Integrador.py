import customtkinter as ctk
from tkinter import messagebox
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# ---------- ARCHIVOS Y DATOS ----------

PRODUCTOS_FILE = "productos.txt"
VENTAS_FILE = "ventas.txt"

stock = {}  # Se cargará desde archivo
ventas = []  # Se irá escribiendo en archivo (no se carga al iniciar)

def cargar_stock():
    global stock
    if not os.path.exists(PRODUCTOS_FILE):
        return
    with open(PRODUCTOS_FILE, "r", encoding="utf-8") as f:
        for linea in f:
            partes = linea.strip().split(",")
            if len(partes) == 3:
                nombre, cantidad, precio = partes
                stock[nombre] = {
                    "cantidad": int(cantidad),
                    "precio": float(precio)
                }

def guardar_stock():
    with open(PRODUCTOS_FILE, "w", encoding="utf-8") as f:
        for nombre, datos in stock.items():
            f.write(f"{nombre},{datos['cantidad']},{datos['precio']}\n")

def guardar_venta_txt(empleado, detalle_dict):
    with open(VENTAS_FILE, "a", encoding="utf-8") as f:
        f.write(f"Empleado: {empleado}\n")
        total = 0
        for prod, cant in detalle_dict.items():
            precio = stock[prod]["precio"]
            subtotal = precio * cant
            total += subtotal
            f.write(f"Producto - Cant: {prod} - Subtotal: ${subtotal:.2f}\n")
        f.write(f"Total venta: ${total:.2f}\n---\n")

# ---------- FUNCIONES BASE ----------

ventana = None

def centrar_ventana(win, ancho, alto):
    win.update_idletasks()
    x = (win.winfo_screenwidth() // 2) - (ancho // 2)
    y = (win.winfo_screenheight() // 2) - (alto // 2)
    win.geometry(f"{ancho}x{alto}+{x}+{y}")
    win.attributes("-topmost", True)
    win.after(300, lambda: win.attributes("-topmost", False))

def cerrar_todo():
    global ventana
    if ventana:
        ventana.destroy()

# -------- AYUDA EMPLEADO Y ADMIN --------

def ventana_ayuda_empleado():
    ayuda_win = ctk.CTkToplevel(ventana)
    ayuda_win.title("Enviar ayuda")
    ayuda_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(ayuda_win, 400, 250)

    ctk.CTkLabel(ayuda_win, text="Escribe tu mensaje de ayuda:").pack(pady=10)
    entry_ayuda = ctk.CTkTextbox(ayuda_win, width=350, height=100)
    entry_ayuda.pack(pady=10)

    resultado = ctk.CTkLabel(ayuda_win, text="")
    resultado.pack(pady=5)

    def guardar_ayuda():
        mensaje = entry_ayuda.get("0.0", "end").strip()
        if mensaje:
            with open("ayuda.txt", "a", encoding="utf-8") as f:
                f.write(mensaje + "\n---\n")
            resultado.configure(text="¡Mensaje enviado!", text_color="green")
            entry_ayuda.delete("0.0", "end")
        else:
            resultado.configure(text="El mensaje está vacío.", text_color="red")

    ctk.CTkButton(ayuda_win, text="Enviar", command=guardar_ayuda).pack(pady=10)

def ventana_ayuda_admin():
    ayuda_admin_win = ctk.CTkToplevel(ventana)
    ayuda_admin_win.title("Ayuda de empleados")
    ayuda_admin_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(ayuda_admin_win, 500, 400)

    ctk.CTkLabel(ayuda_admin_win, text="Mensajes de ayuda recibidos:").pack(pady=10)
    textbox = ctk.CTkTextbox(ayuda_admin_win, width=450, height=300)
    textbox.pack(pady=10)

    try:
        with open("ayuda.txt", "r", encoding="utf-8") as f:
            contenido = f.read()
            if contenido.strip():
                textbox.insert("end", contenido)
            else:
                textbox.insert("end", "No hay mensajes de ayuda.")
    except FileNotFoundError:
        textbox.insert("end", "No hay mensajes de ayuda.")

#PARTE 2

# -------- GESTIÓN DE STOCK ----------

def ventana_gestionar_stock():
    global stock_win
    stock_win = ctk.CTkToplevel(ventana)
    stock_win.title("Gestionar Stock")
    stock_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(stock_win, 700, 500)

    productos_frame = ctk.CTkFrame(stock_win)
    productos_frame.pack(pady=10, padx=10, fill="both", expand=True)

    productos_listbox = ctk.CTkTextbox(productos_frame, width=650, height=300, state="disabled")
    productos_listbox.pack(pady=5)

    def actualizar_lista_stock():
        productos_listbox.configure(state="normal")
        productos_listbox.delete("0.0", "end")
        productos_listbox.insert("end", f"{'Producto':<20}{'Cantidad':<10}{'Precio':<10}\n")
        productos_listbox.insert("end", "-"*50 + "\n")
        for prod, info in stock.items():
            productos_listbox.insert("end", f"{prod:<20}{info['cantidad']:<10}{'$'+format(info['precio'], '.2f'):<10}\n")
        productos_listbox.configure(state="disabled")

    actualizar_lista_stock()

    def modificar_producto():
        def guardar_cambios():
            prod = prod_var.get().strip()
            try:
                cant = int(cant_entry.get())
                prec = float(precio_entry.get())
                if cant < 0 or prec < 0:
                    raise ValueError
                if prod not in stock:
                    messagebox.showerror("Error", "Producto no existe.")
                    return
                stock[prod] = {"cantidad": cant, "precio": round(prec,2)}
                guardar_stock()
                actualizar_lista_stock()
                mod_win.destroy()
            except:
                messagebox.showerror("Error", "Datos inválidos.")

        mod_win = ctk.CTkToplevel(stock_win)
        mod_win.title("Modificar Producto")
        centrar_ventana(mod_win, 350, 220)

        ctk.CTkLabel(mod_win, text="Producto:").pack(pady=5)
        prod_var = ctk.StringVar()
        prod_entry = ctk.CTkComboBox(mod_win, values=list(stock.keys()), variable=prod_var)
        prod_entry.pack(pady=5)

        ctk.CTkLabel(mod_win, text="Cantidad:").pack(pady=5)
        cant_entry = ctk.CTkEntry(mod_win)
        cant_entry.pack(pady=5)

        ctk.CTkLabel(mod_win, text="Precio unitario ($):").pack(pady=5)
        precio_entry = ctk.CTkEntry(mod_win)
        precio_entry.pack(pady=5)

        ctk.CTkButton(mod_win, text="Guardar", command=guardar_cambios).pack(pady=10)

    def añadir_producto():
        def agregar():
            prod = nombre_entry.get().strip()
            try:
                cant = int(cantidad_entry.get())
                prec = float(precio_entry.get())
                if not prod or cant < 0 or prec < 0:
                    raise ValueError
                if prod in stock:
                    messagebox.showerror("Error", "Producto ya existe.")
                    return
                stock[prod] = {"cantidad": cant, "precio": round(prec, 2)}
                guardar_stock()
                actualizar_lista_stock()
                add_win.destroy()
            except:
                messagebox.showerror("Error", "Datos inválidos.")

        add_win = ctk.CTkToplevel(stock_win)
        add_win.title("Añadir Producto")
        centrar_ventana(add_win, 350, 220)

        ctk.CTkLabel(add_win, text="Nombre del producto:").pack(pady=5)
        nombre_entry = ctk.CTkEntry(add_win)
        nombre_entry.pack(pady=5)

        ctk.CTkLabel(add_win, text="Cantidad:").pack(pady=5)
        cantidad_entry = ctk.CTkEntry(add_win)
        cantidad_entry.pack(pady=5)

        ctk.CTkLabel(add_win, text="Precio unitario ($):").pack(pady=5)
        precio_entry = ctk.CTkEntry(add_win)
        precio_entry.pack(pady=5)

        ctk.CTkButton(add_win, text="Agregar", command=agregar).pack(pady=10)

    def quitar_producto():
        def quitar():
            prod = prod_var.get().strip()
            try:
                cant = int(cant_entry.get())
                if prod not in stock or cant <= 0 or cant > stock[prod]["cantidad"]:
                    raise ValueError
                stock[prod]["cantidad"] -= cant
                if stock[prod]["cantidad"] == 0:
                    del stock[prod]
                guardar_stock()
                actualizar_lista_stock()
                quitar_win.destroy()
            except:
                messagebox.showerror("Error", "Datos inválidos.")

        quitar_win = ctk.CTkToplevel(stock_win)
        quitar_win.title("Quitar Producto")
        centrar_ventana(quitar_win, 350, 180)

        ctk.CTkLabel(quitar_win, text="Producto:").pack(pady=5)
        prod_var = ctk.StringVar()
        prod_combo = ctk.CTkComboBox(quitar_win, values=list(stock.keys()), variable=prod_var)
        prod_combo.pack(pady=5)

        ctk.CTkLabel(quitar_win, text="Cantidad a quitar:").pack(pady=5)
        cant_entry = ctk.CTkEntry(quitar_win)
        cant_entry.pack(pady=5)

        ctk.CTkButton(quitar_win, text="Quitar", command=quitar).pack(pady=10)

    botones_frame = ctk.CTkFrame(stock_win)
    botones_frame.pack(pady=5)

    ctk.CTkButton(botones_frame, text="Añadir Producto", command=añadir_producto).grid(row=0, column=0, padx=10)
    ctk.CTkButton(botones_frame, text="Quitar Producto", command=quitar_producto).grid(row=0, column=1, padx=10)
    ctk.CTkButton(botones_frame, text="Modificar Producto", command=modificar_producto).grid(row=0, column=2, padx=10)
    ctk.CTkButton(botones_frame, text="Salir", command=stock_win.destroy).grid(row=0, column=3, padx=10)

# ---------- VENTAS -----------

def ventana_realizar_venta(usuario_actual):
    venta_win = ctk.CTkToplevel(ventana)
    venta_win.title("Realizar Venta")
    venta_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(venta_win, 700, 550)

    ctk.CTkLabel(venta_win, text=f"Empleado: {usuario_actual}").pack(pady=10)

    seleccionar_frame = ctk.CTkFrame(venta_win)
    seleccionar_frame.pack(pady=5, padx=10, fill="x")

    ctk.CTkLabel(seleccionar_frame, text="Producto:").grid(row=0, column=0, padx=5, pady=5)
    producto_var = ctk.StringVar()
    producto_combo = ctk.CTkComboBox(seleccionar_frame, values=list(stock.keys()), variable=producto_var)
    producto_combo.grid(row=0, column=1, padx=5, pady=5)

    ctk.CTkLabel(seleccionar_frame, text="Cantidad:").grid(row=0, column=2, padx=5, pady=5)
    cantidad_entry = ctk.CTkEntry(seleccionar_frame, width=50)
    cantidad_entry.grid(row=0, column=3, padx=5, pady=5)

    detalle_frame = ctk.CTkFrame(venta_win)
    detalle_frame.pack(pady=10, padx=10, fill="both", expand=True)

    detalle_text = ctk.CTkTextbox(detalle_frame, width=650, height=300, state="disabled")
    detalle_text.pack()

    lista_venta = {}

    def actualizar_detalle():
        detalle_text.configure(state="normal")
        detalle_text.delete("0.0", "end")
        total = 0
        for prod, cant in lista_venta.items():
            precio = stock[prod]["precio"]
            subtotal = precio * cant
            total += subtotal
            detalle_text.insert("end", f"{prod:<20}{cant:<10}{'$'+format(precio, '.2f'):<15}{'$'+format(subtotal, '.2f')}\n")
        detalle_text.insert("end", "-"*60 + f"\nTOTAL: ${total:.2f}")
        detalle_text.configure(state="disabled")

    def agregar_producto_venta():
        prod = producto_var.get().strip()
        try:
            cant = int(cantidad_entry.get())
            if prod not in stock or cant <= 0 or cant > stock[prod]["cantidad"]:
                raise ValueError
            lista_venta[prod] = lista_venta.get(prod, 0) + cant
            actualizar_detalle()
            cantidad_entry.delete(0, "end")
        except:
            messagebox.showerror("Error", "Datos inválidos.")

    def realizar_venta():
        if not lista_venta:
            messagebox.showerror("Error", "Agregá al menos un producto.")
            return
        for prod, cant in lista_venta.items():
            stock[prod]["cantidad"] -= cant
            if stock[prod]["cantidad"] == 0:
                del stock[prod]
        guardar_stock()
        guardar_venta_txt(usuario_actual, lista_venta)
        messagebox.showinfo("Venta realizada", "Venta registrada correctamente.")
        venta_win.destroy()

    botones_frame = ctk.CTkFrame(venta_win)
    botones_frame.pack(pady=10)

    ctk.CTkButton(botones_frame, text="Agregar Producto", command=agregar_producto_venta).grid(row=0, column=0, padx=10)
    ctk.CTkButton(botones_frame, text="Realizar Venta", command=realizar_venta).grid(row=0, column=1, padx=10)
    ctk.CTkButton(botones_frame, text="Cancelar", command=venta_win.destroy).grid(row=0, column=2, padx=10)

# -------- VER VENTAS -----------

def ventana_ver_ventas():
    ventas_win = ctk.CTkToplevel(ventana)
    ventas_win.title("Ventas Registradas")
    ventas_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(ventas_win, 700, 500)

    lista_text = ctk.CTkTextbox(ventas_win, width=650, height=400)
    lista_text.pack(pady=10)

    def cargar_ventas_txt():
        if not os.path.exists(VENTAS_FILE):
            return "No hay ventas registradas."
        with open(VENTAS_FILE, "r", encoding="utf-8") as f:
            return f.read()

    def limpiar_ventas():
        with open(VENTAS_FILE, "w", encoding="utf-8"):
            pass
        lista_text.configure(state="normal")
        lista_text.delete("0.0", "end")
        lista_text.insert("end", "Historial de ventas eliminado.")
        lista_text.configure(state="disabled")

    contenido = cargar_ventas_txt()
    lista_text.insert("end", contenido)
    lista_text.configure(state="disabled")

    ctk.CTkButton(ventas_win, text="Limpiar Historial", command=limpiar_ventas).pack(pady=5)

# -------- PANTALLAS PRINCIPALES -----------

def ventana_admin(usuario_actual):
    global ventana
    ventana = ctk.CTk()
    ventana.title(f"LimpioGest - Admin: {usuario_actual}")
    ventana.iconbitmap("LimpioGest.ico")
    centrar_ventana(ventana, 700, 500)

    ctk.CTkLabel(ventana, text=f"Bienvenido Admin {usuario_actual}", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

    btn_frame = ctk.CTkFrame(ventana)
    btn_frame.pack(pady=10)

    ctk.CTkButton(btn_frame, text="Gestionar Stock", command=ventana_gestionar_stock, width=200).grid(row=0, column=0, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Ver Ventas", command=ventana_ver_ventas, width=200).grid(row=0, column=1, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Leer Ayuda Empleados", command=ventana_ayuda_admin, width=200).grid(row=1, column=0, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Cerrar Sesión", command=cerrar_todo).grid(row=1, column=1, padx=10, pady=10)

    ventana.protocol("WM_DELETE_WINDOW", cerrar_todo)
    ventana.mainloop()

def ventana_empleado(usuario_actual):
    global ventana
    ventana = ctk.CTk()
    ventana.title(f"LimpioGest - Empleado: {usuario_actual}")
    ventana.iconbitmap("LimpioGest.ico")
    centrar_ventana(ventana, 700, 450)

    ctk.CTkLabel(ventana, text=f"Bienvenido {usuario_actual}", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)

    btn_frame = ctk.CTkFrame(ventana)
    btn_frame.pack(pady=10)

    ctk.CTkButton(btn_frame, text="Realizar Venta", command=lambda: ventana_realizar_venta(usuario_actual), width=200).grid(row=0, column=0, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Ver Ventas", command=ventana_ver_ventas, width=200).grid(row=0, column=1, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Enviar Ayuda", command=ventana_ayuda_empleado, width=200).grid(row=1, column=0, padx=10, pady=10)
    ctk.CTkButton(btn_frame, text="Cerrar Sesión", command=cerrar_todo).grid(row=1, column=1, padx=10, pady=10)

    ventana.protocol("WM_DELETE_WINDOW", cerrar_todo)
    ventana.mainloop()

# -------- LOGIN E INICIO -----------

usuarios = {
    "admin": {"password": "admin123", "rol": "admin"},
    "juan": {"password": "empleado1", "rol": "empleado"},
    "maria": {"password": "empleado2", "rol": "empleado"},
}

def ventana_login():
    cargar_stock()
    login_win = ctk.CTk()
    login_win.title("LimpioGest - Login")
    login_win.iconbitmap("LimpioGest.ico")
    centrar_ventana(login_win, 400, 300)

    ctk.CTkLabel(login_win, text="Usuario:").pack(pady=10)
    usuario_entry = ctk.CTkEntry(login_win)
    usuario_entry.pack(pady=5)

    ctk.CTkLabel(login_win, text="Contraseña:").pack(pady=10)
    password_entry = ctk.CTkEntry(login_win, show="*")
    password_entry.pack(pady=5)

    resultado = ctk.CTkLabel(login_win, text="")
    resultado.pack(pady=5)

    def intentar_login():
        usuario = usuario_entry.get().strip()
        password = password_entry.get().strip()
        if usuario in usuarios and usuarios[usuario]["password"] == password:
            login_win.destroy()
            if usuarios[usuario]["rol"] == "admin":
                ventana_admin(usuario)
            else:
                ventana_empleado(usuario)
        else:
            resultado.configure(text="Usuario o contraseña incorrectos", text_color="red")

    ctk.CTkButton(login_win, text="Ingresar", command=intentar_login).pack(pady=20)
    login_win.protocol("WM_DELETE_WINDOW", login_win.destroy)
    login_win.mainloop()

if __name__ == "__main__":
    ventana_login()