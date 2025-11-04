import tkinter as tk
from tkinter import messagebox, Toplevel, PhotoImage
import sqlite3
import os

DB_NAME = "tienda.db"

def conectar_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE,
            precio INTEGER,
            imagen TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto TEXT,
            cantidad INTEGER,
            total INTEGER
        )
    """)
    conn.commit()
    return conn

conn = conectar_db()
cursor = conn.cursor()

productos_iniciales = [
    ("Hamburguesa", 15000, "hamburguesa.png"),
    ("Pizza", 25000, "pizza.png"),
    ("Perro Caliente", 12000, "perro.png"),
]

for p in productos_iniciales:
    cursor.execute("INSERT OR IGNORE INTO productos (nombre, precio, imagen) VALUES (?, ?, ?)", p)
conn.commit()


cursor.execute("SELECT nombre, precio, imagen FROM productos")
productos = {nombre: {"precio": precio, "imagen": imagen} for nombre, precio, imagen in cursor.fetchall()}


carrito = {}


def seleccionar_cantidad(nombre_producto):
    ventana_cantidad = Toplevel(root)
    ventana_cantidad.title(f"Seleccionar cantidad - {nombre_producto}")
    ventana_cantidad.geometry("300x200")

    tk.Label(ventana_cantidad, text=f"{nombre_producto}", font=("Arial", 14)).pack(pady=10)
    tk.Label(ventana_cantidad, text="Cantidad:").pack()

    cantidad_var = tk.IntVar(value=1)
    tk.Entry(ventana_cantidad, textvariable=cantidad_var, width=5).pack(pady=5)

    def confirmar_cantidad():
        cantidad = cantidad_var.get()
        if cantidad <= 0:
            messagebox.showerror("Error", "La cantidad debe ser mayor que 0")
            return
        carrito[nombre_producto] = carrito.get(nombre_producto, 0) + cantidad
        messagebox.showinfo("Agregado", f"{cantidad} {nombre_producto}(s) agregado(s) al carrito.")
        ventana_cantidad.destroy()

    tk.Button(ventana_cantidad, text="Confirmar", command=confirmar_cantidad, bg="green", fg="white").pack(pady=10)


def ver_pedido():
    if not carrito:
        messagebox.showinfo("Pedido vacío", "No has seleccionado ningún producto.")
        return

    ventana_pedido = Toplevel(root)
    ventana_pedido.title("Tu pedido")
    ventana_pedido.geometry("350x300")

    total = 0
    for producto, cantidad in carrito.items():
        precio = productos[producto]["precio"]
        subtotal = precio * cantidad
        total += subtotal
        tk.Label(ventana_pedido, text=f"{producto} x{cantidad} - ${subtotal:,}", font=("Arial", 12)).pack(anchor="w")

    tk.Label(ventana_pedido, text=f"TOTAL: ${total:,}", font=("Arial", 14, "bold")).pack(pady=10)

    tk.Button(ventana_pedido, text="Confirmar pago", bg="blue", fg="white",
              command=lambda: confirmar_pago(total)).pack(pady=10)


def confirmar_pago(total):
    if not carrito:
        messagebox.showinfo("Pedido vacío", "No hay productos en el carrito.")
        return

    for producto, cantidad in carrito.items():
        subtotal = productos[producto]["precio"] * cantidad
        cursor.execute("INSERT INTO pedidos (producto, cantidad, total) VALUES (?, ?, ?)",
                       (producto, cantidad, subtotal))
    conn.commit()

    ventana_pago = Toplevel(root)
    ventana_pago.title("Pago")
    ventana_pago.geometry("300x150")

    tk.Label(ventana_pago, text=f"Tu pedido vale: ${total:,}", font=("Arial", 14, "bold")).pack(pady=20)
    tk.Button(ventana_pago, text="Aceptar", bg="green", fg="white",
              command=lambda: [ventana_pago.destroy(), carrito.clear()]).pack()

def ver_historial():
    ventana_historial = Toplevel(root)
    ventana_historial.title("Historial de Pedidos")
    ventana_historial.geometry("400x300")

    cursor.execute("SELECT producto, cantidad, total FROM pedidos")
    pedidos = cursor.fetchall()

    if not pedidos:
        tk.Label(ventana_historial, text="No hay pedidos registrados.").pack(pady=20)
        return

    tk.Label(ventana_historial, text="Pedidos anteriores:", font=("Arial", 14, "bold")).pack(pady=10)

    for p in pedidos:
        tk.Label(ventana_historial, text=f"{p[0]} x{p[1]} - ${p[2]:,}", font=("Arial", 12)).pack(anchor="w", padx=10)

root = tk.Tk()
root.title("Tienda de Comidas 🍔")
root.geometry("650x450")

tk.Label(root, text="Selecciona tus productos", font=("Arial", 18, "bold")).pack(pady=10)

frame_productos = tk.Frame(root)
frame_productos.pack()


for nombre, datos in productos.items():
    frame = tk.Frame(frame_productos, padx=10, pady=10, relief="ridge", borderwidth=2)
    frame.pack(side="left", padx=10, pady=10)

    try:
        imagen = PhotoImage(file=datos["imagen"])
        imagen = imagen.subsample(4, 4)
        tk.Label(frame, image=imagen).pack()
        frame.imagen = imagen
    except Exception:
        tk.Label(frame, text="[Imagen no disponible]").pack()

    tk.Label(frame, text=nombre, font=("Arial", 12, "bold")).pack(pady=5)
    tk.Label(frame, text=f"${datos['precio']:,}").pack()
    tk.Button(frame, text="Seleccionar", bg="orange", command=lambda n=nombre: seleccionar_cantidad(n)).pack(pady=5)


tk.Button(root, text="Ver Pedido 🛒", bg="green", fg="white", command=ver_pedido, width=20).pack(pady=10)
tk.Button(root, text="Ver Historial 📜", bg="gray", fg="white", command=ver_historial, width=20).pack(pady=5)

root.mainloop()


conn.close()
