# Portal de Horarios – Liceo Los Alerces

Prototipo de sitio web educativo desarrollado con **Django, Python, SQLite, HTML y CSS** para el Proyecto Final RA3 de la asignatura *Diseño y Programación Web* (Universidad de Los Lagos).

## 1. Propósito y funciones principales
El sitio centraliza los horarios semanales docentes del establecimiento ficticio **Liceo Los Alerces** con dos perfiles diferenciados:

* **Docente:** Inicia y cierra sesión, consulta únicamente su propio horario semanal (día, bloque horario, curso y asignatura) —verificado desde el servidor— y puede descargarlo en formato Excel (`.xlsx`).
* **Jefatura:** Utiliza el panel administrativo de Django (`/admin/`) para crear cuentas de docentes y registrar o modificar sus asignaciones horarias manualmente, evitando choques de bloque para un mismo docente.

## 2. Organización del proyecto
* `portal_horarios/`: Configuración general (`settings.py`) y rutas principales (`urls.py`).
* `horarios/models.py`: Modelos de SQLite (`Curso`, `Asignatura`, `BloqueHorario` y `Asignacion`).
* `horarios/views.py`: Lógica de inicio/cierre de sesión, filtro de horario propio en servidor y exportación a Excel.
* `horarios/admin.py`: Configuración del panel administrativo para Jefatura.
* `horarios/migrations/`: Migraciones de base de datos listas para aplicar.
* `horarios/templates/horarios/`: Plantillas HTML accesibles (`base.html`, `login.html`, `mi_horario.html`).
* `horarios/static/horarios/css/estilos.css`: Estilos con paleta verificada (WCAG 2.2 AA).

## 3. Requisitos previos e instalación
Se requiere **Python 3.10 o superior**.

1. Clonar o descargar este repositorio y abrir una terminal en la carpeta del proyecto.
2. Crear y activar el entorno virtual:
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## 4. Preparar la base de datos y datos ficticios
1. Aplicar las migraciones para crear `db.sqlite3`:
   ```bash
   python manage.py migrate
   ```
2. Crear la cuenta de **Jefatura** (administrador):
   ```bash
   python manage.py createsuperuser
   ```
   *(Ejemplo ficticio: usuario `jefatura`, correo `jefatura@losalerces.cl` y la contraseña que elijas).*
3. Cargar los cursos, asignaturas, bloques horarios y las dos cuentas docentes ficticias (`cmorales` y `jperez`) con horarios diferentes:
   ```bash
   python manage.py cargar_datos_prueba
   ```
   El comando pedirá por consola una contraseña temporal para las cuentas de prueba (no se guardan contraseñas en el código).

## 5. Iniciar el sistema y Manual de Usuario

Ejecutar el servidor local:
```bash
python manage.py runserver
```
Abrir el navegador en **http://127.0.0.1:8000/**.

### Uso como Docente
1. En la pantalla **Iniciar sesión**, ingresar con una cuenta docente ficticia (por ejemplo, `cmorales`).
2. El sistema redirige a **Mi Horario Semanal** (`/horario/`), mostrando únicamente los bloques asignados a esa cuenta.
3. Opcionalmente, hacer clic en **Descargar en Excel (.xlsx)** para guardar el horario propio.
4. Hacer clic en **Cerrar sesión** antes de probar con la segunda cuenta (`jperez`) para comprobar que cada docente ve solo su horario.

### Uso como Jefatura
1. Iniciar sesión con la cuenta de Jefatura (se redirige automáticamente a `/admin/`).
2. En **Usuarios**, crear nuevas cuentas docentes (dejando desmarcada la casilla *Estado de staff* para que sean docentes y no jefatura).
3. En **Asignaciones horarias**, registrar o modificar clases eligiendo docente, día, bloque, curso y asignatura. Si falta un campo obligatorio o el docente ya tiene clase en ese bloque, el formulario avisa y no guarda el cambio.
4. Detener el servidor (`Ctrl + C`), volver a ejecutar `python manage.py runserver` y comprobar que los cambios siguen guardados en SQLite.

## 6. Resguardo de datos y licencias
* No se suben al repositorio el entorno virtual (`.venv`), la base `db.sqlite3`, archivos `.env`, claves de producción ni datos personales reales (todo controlado en `.gitignore`).
* Código fuente bajo **licencia MIT**. Librerías de terceros: **Django** (BSD) y **openpyxl** (MIT).
