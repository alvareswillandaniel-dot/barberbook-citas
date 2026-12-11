import csv
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime


class BarberBookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BarberBook - Destiny Studio Barbería (v3.0)")
        self.root.geometry("960x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.cita_seleccionada_id = None
        self.iniciar_bd()
        self.crear_interfaz()
        self.cargar_citas()

    def iniciar_bd(self):
        self.conn = sqlite3.connect("destiny_studio.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT NOT NULL,
                telefono TEXT NOT NULL,
                servicio TEXT NOT NULL,
                precio REAL NOT NULL,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                estado TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def crear_interfaz(self):
        # Encabezado
        header = tk.Frame(self.root, bg="#11111b", height=58)
        header.pack(fill="x")
        tk.Label(
            header,
            text="DESTINY STUDIO BARBERÍA  |  Sistema de Gestión de Citas (v3.0)",
            font=("Segoe UI", 14, "bold"),
            fg="#f9e2af",
            bg="#11111b"
        ).pack(pady=14)

        contenedor = tk.Frame(self.root, bg="#1e1e2e")
        contenedor.pack(fill="both", expand=True, padx=15, pady=12)

        # Panel Izquierdo: Formulario
        panel_izq = tk.LabelFrame(
            contenedor,
            text=" Gestión de Cita ",
            font=("Segoe UI", 10, "bold"),
            fg="#89b4fa",
            bg="#1e1e2e",
            padx=12,
            pady=10
        )
        panel_izq.place(x=0, y=0, width=320, height=510)

        self.servicios_tarifas = {
            "Corte Clásico ($5.00)": 5.00,
            "Fade / Degradado ($7.00)": 7.00,
            "Corte + Barba ($10.00)": 10.00,
            "Perfilado de Barba ($4.00)": 4.00,
            "Corte Niño ($4.50)": 4.50,
            "Paquete VIP Completo ($15.00)": 15.00
        }

        tk.Label(panel_izq, text="Nombre del Cliente:", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_cliente = tk.Entry(panel_izq, font=("Segoe UI", 10), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_cliente.pack(fill="x", pady=(2, 8), ipady=4)

        tk.Label(panel_izq, text="Teléfono (ej. 7000-0000):", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_telefono = tk.Entry(panel_izq, font=("Segoe UI", 10), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_telefono.pack(fill="x", pady=(2, 8), ipady=4)

        tk.Label(panel_izq, text="Servicio:", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.combo_servicio = ttk.Combobox(
            panel_izq,
            values=list(self.servicios_tarifas.keys()),
            state="readonly",
            font=("Segoe UI", 9)
        )
        self.combo_servicio.current(0)
        self.combo_servicio.pack(fill="x", pady=(2, 8), ipady=3)

        tk.Label(panel_izq, text="Fecha (DD/MM/AAAA):", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_fecha = tk.Entry(panel_izq, font=("Segoe UI", 10), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.entry_fecha.pack(fill="x", pady=(2, 8), ipady=4)

        tk.Label(panel_izq, text="Hora (HH:MM, ej. 14:30):", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_hora = tk.Entry(panel_izq, font=("Segoe UI", 10), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_hora.pack(fill="x", pady=(2, 8), ipady=4)

        tk.Label(panel_izq, text="Estado de la Cita:", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(anchor="w")
        self.combo_estado = ttk.Combobox(
            panel_izq,
            values=["Pendiente", "Atendida", "Cancelada"],
            state="readonly",
            font=("Segoe UI", 9)
        )
        self.combo_estado.current(0)
        self.combo_estado.pack(fill="x", pady=(2, 12), ipady=3)

        tk.Button(
            panel_izq, text="Guardar Nueva Cita", command=self.guardar_cita,
            bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2"
        ).pack(fill="x", pady=3, ipady=5)

        tk.Button(
            panel_izq, text="Actualizar Cita Seleccionada", command=self.actualizar_cita,
            bg="#89b4fa", fg="#11111b", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2"
        ).pack(fill="x", pady=3, ipady=5)

        tk.Button(
            panel_izq, text="Eliminar Cita", command=self.eliminar_cita,
            bg="#f38ba8", fg="#11111b", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2"
        ).pack(fill="x", pady=3, ipady=5)

        tk.Button(
            panel_izq, text="Limpiar Campos", command=self.limpiar_campos,
            bg="#45475a", fg="white", font=("Segoe UI", 9), relief="flat", cursor="hand2"
        ).pack(fill="x", pady=3, ipady=4)

        # Panel Derecho: Filtros, Tabla y Resumen
        panel_der = tk.Frame(contenedor, bg="#1e1e2e")
        panel_der.place(x=335, y=0, width=595, height=510)

        # Barra superior de búsqueda
        barra_filtro = tk.Frame(panel_der, bg="#1e1e2e")
        barra_filtro.pack(fill="x", pady=(0, 8))

        tk.Label(barra_filtro, text="Cliente:", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(side="left")
        self.entry_buscar_cliente = tk.Entry(barra_filtro, width=14, font=("Segoe UI", 9), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_buscar_cliente.pack(side="left", padx=(4, 4), ipady=3)
        self.entry_buscar_cliente.bind("<KeyRelease>", lambda e: self.buscar_por_cliente())

        tk.Label(barra_filtro, text="Fecha:", fg="white", bg="#1e1e2e", font=("Segoe UI", 9)).pack(side="left", padx=(6, 0))
        self.entry_filtro_fecha = tk.Entry(barra_filtro, width=11, font=("Segoe UI", 9), bg="#313244", fg="white", insertbackground="white", relief="flat")
        self.entry_filtro_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.entry_filtro_fecha.pack(side="left", padx=4, ipady=3)

        tk.Button(
            barra_filtro, text="Filtrar Fecha", command=self.filtrar_citas,
            bg="#89b4fa", fg="#11111b", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2"
        ).pack(side="left", padx=2, ipady=2, ipadx=5)

        tk.Button(
            barra_filtro, text="Ver Todas", command=self.ver_todas,
            bg="#cba6f7", fg="#11111b", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2"
        ).pack(side="left", padx=2, ipady=2, ipadx=5)

        tk.Button(
            barra_filtro, text="Exportar CSV", command=self.exportar_csv,
            bg="#f9e2af", fg="#11111b", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2"
        ).pack(side="right", ipady=2, ipadx=6)

        # Tabla
        marco_tabla = tk.LabelFrame(
            panel_der,
            text=" Agenda de Citas (Haz clic en una fila para editar) ",
            font=("Segoe UI", 10, "bold"),
            fg="#89b4fa",
            bg="#1e1e2e",
            padx=6,
            pady=6
        )
        marco_tabla.pack(fill="both", expand=True)

        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Treeview", background="#313244", foreground="white", fieldbackground="#313244", rowheight=26, font=("Segoe UI", 9))
        estilo.configure("Treeview.Heading", background="#11111b", foreground="#f9e2af", font=("Segoe UI", 9, "bold"))
        estilo.map("Treeview", background=[("selected", "#585b70")])

        columnas = ("ID", "Cliente", "Teléfono", "Servicio", "Precio", "Fecha", "Hora", "Estado")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=13)

        anchos = {"ID": 35, "Cliente": 115, "Teléfono": 80, "Servicio": 140, "Precio": 55, "Fecha": 75, "Hora": 50, "Estado": 70}
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=anchos[col], anchor="center" if col in ("ID", "Precio", "Fecha", "Hora", "Estado") else "w")

        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_fila)

        # Resumen financiero inferior
        self.lbl_resumen = tk.Label(
            panel_der,
            text="Citas Activas: 0  |  Ingresos Cobrados: $0.00  |  Total Proyectado: $0.00",
            font=("Segoe UI", 10, "bold"),
            fg="#a6e3a1",
            bg="#11111b",
            pady=8
        )
        self.lbl_resumen.pack(fill="x", pady=(8, 0))

    def validar_datos(self, cliente, telefono, fecha, hora):
        if not cliente or not telefono or not fecha or not hora:
            messagebox.showwarning("Campos incompletos", "Por favor completa todos los campos obligatorios.")
            return False
        try:
            datetime.strptime(fecha, "%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Fecha inválida", "Usa el formato DD/MM/AAAA (ejemplo: 11/12/2026).")
            return False
        try:
            datetime.strptime(hora, "%H:%M")
        except ValueError:
            messagebox.showerror("Hora inválida", "Usa el formato 24 horas HH:MM (ejemplo: 14:30).")
            return False
        return True

    def existe_choque_horario(self, fecha, hora, excluir_id=None):
        if excluir_id:
            self.cursor.execute(
                "SELECT id FROM citas WHERE fecha=? AND hora=? AND estado!='Cancelada' AND id!=?",
                (fecha, hora, excluir_id)
            )
        else:
            self.cursor.execute(
                "SELECT id FROM citas WHERE fecha=? AND hora=? AND estado!='Cancelada'",
                (fecha, hora)
            )
        return self.cursor.fetchone() is not None

    def guardar_cita(self):
        cliente = self.entry_cliente.get().strip()
        telefono = self.entry_telefono.get().strip()
        servicio = self.combo_servicio.get()
        precio = self.servicios_tarifas[servicio]
        fecha = self.entry_fecha.get().strip()
        hora = self.entry_hora.get().strip()
        estado = self.combo_estado.get()

        if not self.validar_datos(cliente, telefono, fecha, hora):
            return

        if estado != "Cancelada" and self.existe_choque_horario(fecha, hora):
            messagebox.showerror("Horario ocupado", f"Ya existe una cita agendada el {fecha} a las {hora}.")
            return

        self.cursor.execute(
            "INSERT INTO citas (cliente, telefono, servicio, precio, fecha, hora, estado) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (cliente, telefono, servicio, precio, fecha, hora, estado)
        )
        self.conn.commit()
        self.limpiar_campos()
        self.cargar_citas()
        messagebox.showinfo("Cita guardada", "La cita se registró correctamente.")

    def seleccionar_fila(self, event):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        valores = self.tabla.item(seleccion[0], "values")
        self.cita_seleccionada_id = valores[0]

        self.entry_cliente.delete(0, tk.END)
        self.entry_cliente.insert(0, valores[1])

        self.entry_telefono.delete(0, tk.END)
        self.entry_telefono.insert(0, valores[2])

        self.combo_servicio.set(valores[3])

        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, valores[5])

        self.entry_hora.delete(0, tk.END)
        self.entry_hora.insert(0, valores[6])

        self.combo_estado.set(valores[7])

    def actualizar_cita(self):
        if not self.cita_seleccionada_id:
            messagebox.showwarning("Sin selección", "Selecciona una cita de la tabla para actualizar.")
            return

        cliente = self.entry_cliente.get().strip()
        telefono = self.entry_telefono.get().strip()
        servicio = self.combo_servicio.get()
        precio = self.servicios_tarifas[servicio]
        fecha = self.entry_fecha.get().strip()
        hora = self.entry_hora.get().strip()
        estado = self.combo_estado.get()

        if not self.validar_datos(cliente, telefono, fecha, hora):
            return

        if estado != "Cancelada" and self.existe_choque_horario(fecha, hora, self.cita_seleccionada_id):
            messagebox.showerror("Horario ocupado", f"Ya existe otra cita el {fecha} a las {hora}.")
            return

        self.cursor.execute("""
            UPDATE citas
            SET cliente=?, telefono=?, servicio=?, precio=?, fecha=?, hora=?, estado=?
            WHERE id=?
        """, (cliente, telefono, servicio, precio, fecha, hora, estado, self.cita_seleccionada_id))
        self.conn.commit()
        self.limpiar_campos()
        self.cargar_citas()
        messagebox.showinfo("Cita actualizada", "Los cambios se guardaron correctamente.")

    def eliminar_cita(self):
        if not self.cita_seleccionada_id:
            messagebox.showwarning("Sin selección", "Selecciona una cita de la tabla para eliminar.")
            return

        if messagebox.askyesno("Confirmar eliminación", "¿Seguro que deseas eliminar esta cita permanentemente?"):
            self.cursor.execute("DELETE FROM citas WHERE id=?", (self.cita_seleccionada_id,))
            self.conn.commit()
            self.limpiar_campos()
            self.cargar_citas()

    def limpiar_campos(self):
        self.cita_seleccionada_id = None
        self.entry_cliente.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.combo_servicio.current(0)
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.entry_hora.delete(0, tk.END)
        self.combo_estado.current(0)
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)

    def poblar_tabla(self, registros):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        citas_activas = 0
        cobrados = 0.0
        proyectado = 0.0

        for r in registros:
            id_c, cli, tel, srv, pre, fec, hor, est = r
            self.tabla.insert("", tk.END, values=(id_c, cli, tel, srv, f"${pre:.2f}", fec, hor, est))
            if est != "Cancelada":
                citas_activas += 1
                proyectado += pre
            if est == "Atendida":
                cobrados += pre

        self.lbl_resumen.config(
            text=f"Citas Activas: {citas_activas}  |  Ingresos Cobrados: ${cobrados:.2f}  |  Total Proyectado: ${proyectado:.2f}"
        )

    def cargar_citas(self, fecha_filtro=None):
        if fecha_filtro:
            self.cursor.execute("SELECT * FROM citas WHERE fecha=? ORDER BY fecha, hora", (fecha_filtro,))
        else:
            self.cursor.execute("SELECT * FROM citas ORDER BY fecha, hora")
        self.poblar_tabla(self.cursor.fetchall())

    def buscar_por_cliente(self):
        texto = self.entry_buscar_cliente.get().strip()
        if not texto:
            self.cargar_citas()
            return
        patron = f"%{texto}%"
        self.cursor.execute(
            "SELECT * FROM citas WHERE cliente LIKE ? OR telefono LIKE ? ORDER BY fecha, hora",
            (patron, patron)
        )
        self.poblar_tabla(self.cursor.fetchall())

    def ver_todas(self):
        self.entry_buscar_cliente.delete(0, tk.END)
        self.cargar_citas()

    def filtrar_citas(self):
        fecha = self.entry_filtro_fecha.get().strip()
        if not fecha:
            messagebox.showwarning("Fecha vacía", "Escribe una fecha en formato DD/MM/AAAA.")
            return
        self.cargar_citas(fecha)

    def exportar_csv(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Archivo CSV (Excel)", "*.csv")],
            initialfile=f"Reporte_BarberBook_{datetime.now().strftime('%d_%m_%Y')}.csv",
            title="Guardar reporte de citas"
        )
        if not ruta:
            return

        self.cursor.execute("SELECT * FROM citas ORDER BY fecha, hora")
        registros = self.cursor.fetchall()

        with open(ruta, mode="w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["ID", "Cliente", "Teléfono", "Servicio", "Precio ($)", "Fecha", "Hora", "Estado"])
            for r in registros:
                escritor.writerow(r)

        messagebox.showinfo("Reporte exportado", f"El reporte se guardó correctamente en:\n{ruta}")


if __name__ == "__main__":
    root = tk.Tk()
    app = BarberBookApp(root)
    root.mainloop()
