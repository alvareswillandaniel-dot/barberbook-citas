<p align="center">
  <img src="logo_destiny.png" alt="Logo Destiny Studio Barbería" width="220"/>
</p>

# BarberBook - Sistema de Gestión de Citas para Destiny Studio Barbería (v3.0)

## Integrante
* **Nombre:** Willian Daniel Cañas Galdamez
* **Carnet:** SMSS099925
* **Asignatura:** Programación Computacional III — Parcial Tercer Cómputo

## Descripción del Proyecto
**BarberBook** es una aplicación de escritorio desarrollada en Python para automatizar la administración de reservas en **Destiny Studio Barbería**. Permite registrar clientes con tarifas automáticas, evitar choques de horarios, actualizar estados de atención, buscar por cliente o fecha, exportar reportes a Excel (`.csv`) y calcular en tiempo real los ingresos cobrados y proyectados.

## Tecnologías Utilizadas
* **Python 3.12** (Lenguaje principal del sistema)
* **Tkinter / ttk** (Interfaz gráfica de usuario)
* **SQLite3** (Base de datos relacional local persistente en `destiny_studio.db`)
* **datetime & csv** (Validación de fechas/horas y exportación de reportes)

## Estructura del Repositorio
* `main.py`: Código fuente principal de la aplicación (v3.0).
* `destiny_studio.db`: Base de datos SQLite con tabla `citas` y registros de prueba.
* `Manual_Usuario_BarberBook.pdf`: Manual de usuario ilustrado paso a paso.
* `requirements.txt`: Especificación de dependencias estándar.
* `logo_destiny.png`: Identidad visual de Destiny Studio Barbería.

## Ejecución
1. Clonar o descargar el repositorio:
   ```bash
   git clone [https://github.com/alvareswillandaniel-dot/barberbook-citas.git](https://github.com/alvareswillandaniel-dot/barberbook-citas.git)
