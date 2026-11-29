import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class BarberBookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BarberBook - Destiny Studio Barbería (v2.0)")
        self.root.geometry("980x560")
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
                estado TEXT NOT NULL DEFAULT 'Pendiente'
            )
        """)
        self.conn.commit()

    def crear_interfaz(self):
        header = tk.Frame(self.root, bg="#181825", pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="DESTINY STUDIO BARBERÍA  |  Sistema de Gestión de Citas (v2.0)",
            font=("Segoe UI", 16, "bold"),
            bg="#181825",
            fg="#f9e2af"
        ).pack()

        contenedor = tk.Frame(self.root, bg="#1e1e2e")
        contenedor.pack(fill="both", expand=True, padx=20, pady=15)

        # --- PANEL IZQUIERDO: FORMULARIO ---
        panel_form = tk.LabelFrame(
            contenedor, text=" Gestión de Cita ", font=("Segoe UI", 11, "bold"),
            bg="#2a2a3c", fg="#89b4fa", padx=15, pady=12
        )
        panel_form.pack(side="left", fill="y", padx=(0, 15))

        tk.Label(panel_form, text="Nombre del Cliente:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.entry_cliente = tk.Entry(panel_form, width=28, font=("Segoe UI", 10))
        self.entry_cliente.pack(pady=(2, 8))

        tk.Label(panel_form, text="Teléfono (ej. 7000-0000):", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.entry_telefono = tk.Entry(panel_form, width=28, font=("Segoe UI", 10))
        self.entry_telefono.pack(pady=(2, 8))

        tk.Label(panel_form, text="Servicio:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.servicios_precios = {
            "Corte Clásico ($5.00)": 5.0,
            "Fade / Degradado ($7.00)": 7.0,
            "Corte + Barba ($10.00)": 10.0,
            "Arreglo de Barba ($4.00)": 4.0,
            "Cejas + Perfilado ($3.00)": 3.0
        }
        self.combo_servicio = ttk.Combobox(
            panel_form,
            values=list(self.servicios_precios.keys()),
            state="readonly",
            width=26,
            font=("Segoe UI", 10)
        )
        self.combo_servicio.current(0)
        self.combo_servicio.pack(pady=(2, 8))

        tk.Label(panel_form, text="Fecha (DD/MM/AAAA):", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.entry_fecha = tk.Entry(panel_form, width=28, font=("Segoe UI", 10))
        self.entry_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.entry_fecha.pack(pady=(2, 8))

        tk.Label(panel_form, text="Hora (HH:MM, ej. 14:30):", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.entry_hora = tk.Entry(panel_form, width=28, font=("Segoe UI", 10))
        self.entry_hora.pack(pady=(2, 8))

        tk.Label(panel_form, text="Estado de la Cita:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 10)).pack(anchor="w")
        self.combo_estado = ttk.Combobox(
            panel_form,
            values=["Pendiente", "Atendida", "Cancelada"],
            state="readonly",
            width=26,
            font=("Segoe UI", 10)
        )
        self.combo_estado.current(0)
        self.combo_estado.pack(pady=(2, 14))

        # Botones CRUD
        tk.Button(
            panel_form, text="Guardar Nueva Cita", command=self.agendar_cita,
            bg="#a6e3a1", fg="#1e1e2e", font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", width=25, pady=5
        ).pack(pady=3)

        tk.Button(
            panel_form, text="Actualizar Cita Seleccionada", command=self.actualizar_cita,
            bg="#89b4fa", fg="#1e1e2e", font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", width=25, pady=5
        ).pack(pady=3)

        tk.Button(
            panel_form, text="Eliminar Cita", command=self.eliminar_cita,
            bg="#f38ba8", fg="#1e1e2e", font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", width=25, pady=5
        ).pack(pady=3)

        tk.Button(
            panel_form, text="Limpiar Campos", command=self.limpiar_campos,
            bg="#585b70", fg="#ffffff", font=("Segoe UI", 9),
            relief="flat", cursor="hand2", width=25, pady=4
        ).pack(pady=(6, 0))

        # --- PANEL DERECHO: FILTROS, TABLA Y RESUMEN ---
        panel_derecho = tk.Frame(contenedor, bg="#1e1e2e")
        panel_derecho.pack(side="right", fill="both", expand=True)

        barra_filtro = tk.Frame(panel_derecho, bg="#2a2a3c", padx=10, pady=8)
        barra_filtro.pack(fill="x", pady=(0, 10))

        tk.Label(barra_filtro, text="Filtrar por Fecha:", bg="#2a2a3c", fg="#cdd6f4", font=("Segoe UI", 9, "bold")).pack(side="left")
        self.entry_filtro_fecha = tk.Entry(barra_filtro, width=14, font=("Segoe UI", 10))
        self.entry_filtro_fecha.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.entry_filtro_fecha.pack(side="left", padx=6)

        tk.Button(
            barra_filtro, text="Buscar Fecha", command=self.filtrar_por_fecha,
            bg="#89b4fa", fg="#1e1e2e", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=8
        ).pack(side="left", padx=3)

        tk.Button(
            barra_filtro, text="Ver Todas", command=self.cargar_citas,
            bg="#cba6f7", fg="#1e1e2e", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=8
        ).pack(side="left", padx=3)

        panel_tabla = tk.LabelFrame(
            panel_derecho, text=" Agenda de Citas (Haz clic en una fila para editar) ",
            font=("Segoe UI", 10, "bold"), bg="#2a2a3c", fg="#89b4fa", padx=10, pady=10
        )
        panel_tabla.pack(fill="both", expand=True)

        columnas = ("ID", "Cliente", "Teléfono", "Servicio", "Precio", "Fecha", "Hora", "Estado")
        self.tabla = ttk.Treeview(panel_tabla, columns=columnas, show="headings", height=14)

        anchos = [30, 125, 85, 135, 55, 80, 55, 75]
        for col, ancho in zip(columnas, anchos):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=ancho, anchor="center")

        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind("<<TreeviewSelect>>", self.seleccionar_fila)

        barra_resumen = tk.Frame(panel_derecho, bg="#181825", padx=12, pady=8)
        barra_resumen.pack(fill="x", pady=(10, 0))

        self.lbl_resumen = tk.Label(
            barra_resumen,
            text="Total Citas: 0  |  Ingresos Atendidos: $0.00  |  Proyectado: $0.00",
            font=("Segoe UI", 10, "bold"),
            bg="#181825",
            fg="#a6e3a1"
        )
        self.lbl_resumen.pack(side="left")

    def validar_datos(self, cliente, telefono, fecha, hora):
        if not cliente or not telefono or not fecha or not hora:
            messagebox.showwarning("Campos incompletos", "Todos los campos son obligatorios.")
            return False
        try:
            datetime.strptime(fecha, "%d/%m/%Y")
        except ValueError:
            messagebox.showerror("Fecha inválida", "Usa el formato DD/MM/AAAA (ejemplo: 29/11/2026).")
            return False
        try:
            datetime.strptime(hora, "%H:%M")
        except ValueError:
            messagebox.showerror("Hora inválida", "Usa el formato 24 horas HH:MM (ejemplo: 15:30).")
            return False
        return True

    def agendar_cita(self):
        cliente = self.entry_cliente.get().strip()
        telefono = self.entry_telefono.get().strip()
        servicio = self.combo_servicio.get()
        precio = self.servicios_precios[servicio]
        fecha = self.entry_fecha.get().strip()
        hora = self.entry_hora.get().strip()
        estado = self.combo_estado.get()

        if not self.validar_datos(cliente, telefono, fecha, hora):
            return

        self.cursor.execute(
            "SELECT * FROM citas WHERE fecha = ? AND hora = ? AND estado != 'Cancelada'",
            (fecha, hora)
        )
        if self.cursor.fetchone():
            messagebox.showerror("Horario ocupado", f"Ya existe una cita activa el {fecha} a las {hora}.")
            return

        self.cursor.execute(
            "INSERT INTO citas (cliente, telefono, servicio, precio, fecha, hora, estado) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (cliente, telefono, servicio, precio, fecha, hora, estado)
        )
        self.conn.commit()
        messagebox.showinfo("Éxito", "Cita agendada correctamente.")
        self.limpiar_campos()
        self.cargar_citas()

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
            messagebox.showwarning("Sin selección", "Selecciona una cita de la tabla para actualizarla.")
            return

        cliente = self.entry_cliente.get().strip()
        telefono = self.entry_telefono.get().strip()
        servicio = self.combo_servicio.get()
        precio = self.servicios_precios[servicio]
        fecha = self.entry_fecha.get().strip()
        hora = self.entry_hora.get().strip()
        estado = self.combo_estado.get()

        if not self.validar_datos(cliente, telefono, fecha, hora):
            return

        self.cursor.execute(
            "SELECT * FROM citas WHERE fecha = ? AND hora = ? AND id != ? AND estado != 'Cancelada'",
            (fecha, hora, self.cita_seleccionada_id)
        )
        if self.cursor.fetchone():
            messagebox.showerror("Horario ocupado", f"Otro cliente ya tiene reservado el {fecha} a las {hora}.")
            return

        self.cursor.execute("""
            UPDATE citas
            SET cliente = ?, telefono = ?, servicio = ?, precio = ?, fecha = ?, hora = ?, estado = ?
            WHERE id = ?
        """, (cliente, telefono, servicio, precio, fecha, hora, estado, self.cita_seleccionada_id))
        self.conn.commit()

        messagebox.showinfo("Actualizado", "Los datos de la cita fueron actualizados.")
        self.limpiar_campos()
        self.cargar_citas()

    def eliminar_cita(self):
        if not self.cita_seleccionada_id:
            messagebox.showwarning("Sin selección", "Selecciona una cita de la tabla para eliminarla.")
            return

        if messagebox.askyesno("Confirmar eliminación", "¿Seguro que deseas eliminar permanentemente esta cita?"):
            self.cursor.execute("DELETE FROM citas WHERE id = ?", (self.cita_seleccionada_id,))
            self.conn.commit()
            messagebox.showinfo("Eliminada", "La cita ha sido eliminada.")
            self.limpiar_campos()
            self.cargar_citas()

    def cargar_citas(self):
        self.cursor.execute("SELECT id, cliente, telefono, servicio, precio, fecha, hora, estado FROM citas ORDER BY fecha, hora")
        self.actualizar_tabla(self.cursor.fetchall())

    def filtrar_por_fecha(self):
        fecha_buscada = self.entry_filtro_fecha.get().strip()
        if not fecha_buscada:
            self.cargar_citas()
            return
        self.cursor.execute(
            "SELECT id, cliente, telefono, servicio, precio, fecha, hora, estado FROM citas WHERE fecha = ? ORDER BY hora",
            (fecha_buscada,)
        )
        self.actualizar_tabla(self.cursor.fetchall())

    def actualizar_tabla(self, registros):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        total_citas = 0
        ingresos_atendidos = 0.0
        ingresos_proyectados = 0.0

        for row in registros:
            row_formateada = (row[0], row[1], row[2], row[3], f"${row[4]:.2f}", row[5], row[6], row[7])
            self.tabla.insert("", tk.END, values=row_formateada)
            if row[7] != "Cancelada":
                total_citas += 1
                ingresos_proyectados += row[4]
                if row[7] == "Atendida":
                    ingresos_atendidos += row[4]

        self.lbl_resumen.config(
            text=f"Citas Activas: {total_citas}  |  Ingresos Cobrados: ${ingresos_atendidos:.2f}  |  Total Proyectado: ${ingresos_proyectados:.2f}"
        )

    def limpiar_campos(self):
        self.cita_seleccionada_id = None
        self.entry_cliente.delete(0, tk.END)
        self.entry_telefono.delete(0, tk.END)
        self.entry_hora.delete(0, tk.END)
        self.combo_servicio.current(0)
        self.combo_estado.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = BarberBookApp(root)
    root.mainloop()
