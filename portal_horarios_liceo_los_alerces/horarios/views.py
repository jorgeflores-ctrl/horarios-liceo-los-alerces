from io import BytesIO
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

from .models import Asignacion, BloqueHorario

DIAS_ORDEN = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]


def inicio(request):
    """Redirige según el estado de sesión y el perfil del usuario."""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("/admin/")
        return redirect("mi_horario")
    return redirect("login")


def iniciar_sesion(request):
    """Pantalla pública de inicio de sesión para docentes y jefatura."""
    if request.user.is_authenticated:
        return inicio(request)

    error = None
    usuario_ingresado = ""

    if request.method == "POST":
        usuario_ingresado = request.POST.get("username", "").strip()
        contrasena = request.POST.get("password", "")

        if not usuario_ingresado or not contrasena:
            error = "Por favor, ingrese su usuario y contraseña."
        else:
            usuario = authenticate(request, username=usuario_ingresado, password=contrasena)
            if usuario is not None:
                login(request, usuario)
                if usuario.is_staff:
                    return redirect("/admin/")
                return redirect("mi_horario")
            error = "Usuario o contraseña incorrectos. Revise sus datos e intente nuevamente."

    return render(
        request,
        "horarios/login.html",
        {"error": error, "usuario_ingresado": usuario_ingresado},
    )


@require_POST
def cerrar_sesion(request):
    """Cierra la sesión actual de forma segura y vuelve al inicio de sesión."""
    logout(request)
    return redirect("login")


def _construir_grilla_docente(usuario):
    """Obtiene en el servidor solo las asignaciones del docente autenticado."""
    asignaciones = (
        Asignacion.objects.filter(docente=usuario)
        .select_related("curso", "asignatura", "bloque")
        .order_by("bloque__numero")
    )
    bloques = list(BloqueHorario.objects.all().order_by("numero"))

    mapa = {}
    for asig in asignaciones:
        mapa[(asig.bloque_id, asig.dia)] = asig

    filas = []
    for bloque in bloques:
        celdas = [mapa.get((bloque.id, dia)) for dia in DIAS_ORDEN]
        filas.append({"bloque": bloque, "celdas": celdas})

    return filas, asignaciones.exists()


@login_required
def mi_horario(request):
    """Muestra el horario semanal perteneciente únicamente al usuario conectado."""
    filas, tiene_asignaciones = _construir_grilla_docente(request.user)
    nombre_docente = request.user.get_full_name() or request.user.username

    return render(
        request,
        "horarios/mi_horario.html",
        {
            "nombre_docente": nombre_docente,
            "dias": DIAS_ORDEN,
            "filas": filas,
            "tiene_asignaciones": tiene_asignaciones,
        },
    )


@login_required
def exportar_horario_excel(request):
    """Exporta a Excel (.xlsx) únicamente el horario del docente autenticado."""
    asignaciones = (
        Asignacion.objects.filter(docente=request.user)
        .select_related("curso", "asignatura", "bloque")
        .order_by("bloque__numero")
    )
    nombre_docente = request.user.get_full_name() or request.user.username

    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Mi Horario"

    # Título
    hoja["A1"] = f"Horario Semanal – {nombre_docente}"
    hoja["A1"].font = Font(bold=True, size=13, color="1F4E79")

    # Encabezados de tabla
    encabezados = ["Día", "Bloque horario", "Curso", "Asignatura"]
    hoja.append([])
    hoja.append(encabezados)

    relleno_encabezado = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    fuente_encabezado = Font(bold=True, color="FFFFFF")
    for col_idx in range(1, 5):
        celda = hoja.cell(row=3, column=col_idx)
        celda.fill = relleno_encabezado
        celda.font = fuente_encabezado
        celda.alignment = Alignment(horizontal="center")

    # Ordenar por día de la semana y luego por número de bloque
    orden_dias = {dia: idx for idx, dia in enumerate(DIAS_ORDEN)}
    asignaciones_ordenadas = sorted(
        asignaciones,
        key=lambda a: (orden_dias.get(a.dia, 99), a.bloque.numero),
    )

    for asig in asignaciones_ordenadas:
        hoja.append([asig.dia, str(asig.bloque), asig.curso.nombre, asig.asignatura.nombre])

    # Ajustar anchos de columna
    anchos = {"A": 15, "B": 28, "C": 18, "D": 24}
    for columna, ancho in anchos.items():
        hoja.column_dimensions[columna].width = ancho

    salida = BytesIO()
    libro.save(salida)
    salida.seek(0)

    respuesta = HttpResponse(
        salida.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    respuesta["Content-Disposition"] = (
        f'attachment; filename="horario_{request.user.username}.xlsx"'
    )
    return respuesta
