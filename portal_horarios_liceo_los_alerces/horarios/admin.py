from django.contrib import admin
from .models import Asignacion, Asignatura, BloqueHorario, Curso

admin.site.site_header = "Portal de Horarios – Liceo Los Alerces (Jefatura)"
admin.site.site_title = "Administración Liceo Los Alerces"
admin.site.index_title = "Gestión de cuentas docentes y horarios"


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Asignatura)
class AsignaturaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(BloqueHorario)
class BloqueHorarioAdmin(admin.ModelAdmin):
    list_display = ("numero", "hora_inicio", "hora_fin")
    ordering = ("numero",)


@admin.register(Asignacion)
class AsignacionAdmin(admin.ModelAdmin):
    list_display = ("docente", "dia", "bloque", "curso", "asignatura")
    list_filter = ("dia", "docente", "curso", "asignatura")
    search_fields = (
        "docente__username",
        "docente__first_name",
        "docente__last_name",
        "curso__nombre",
        "asignatura__nombre",
    )
