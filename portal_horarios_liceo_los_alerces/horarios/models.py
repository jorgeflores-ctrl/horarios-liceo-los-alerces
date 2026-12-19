from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Curso(models.Model):
    nombre = models.CharField("Nombre del curso", max_length=50, unique=True)

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Asignatura(models.Model):
    nombre = models.CharField("Nombre de la asignatura", max_length=80, unique=True)

    class Meta:
        verbose_name = "Asignatura"
        verbose_name_plural = "Asignaturas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class BloqueHorario(models.Model):
    numero = models.PositiveSmallIntegerField("Número de bloque", unique=True)
    hora_inicio = models.TimeField("Hora de inicio")
    hora_fin = models.TimeField("Hora de término")

    class Meta:
        verbose_name = "Bloque horario"
        verbose_name_plural = "Bloques horarios"
        ordering = ["numero"]

    def clean(self):
        if self.hora_inicio and self.hora_fin and self.hora_inicio >= self.hora_fin:
            raise ValidationError("La hora de inicio debe ser anterior a la hora de término.")

    def __str__(self):
        inicio = self.hora_inicio.strftime("%H:%M")
        fin = self.hora_fin.strftime("%H:%M")
        return f"Bloque {self.numero} ({inicio} - {fin})"


class Asignacion(models.Model):
    DIAS_SEMANA = [
        ("Lunes", "Lunes"),
        ("Martes", "Martes"),
        ("Miércoles", "Miércoles"),
        ("Jueves", "Jueves"),
        ("Viernes", "Viernes"),
    ]

    docente = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="asignaciones",
        verbose_name="Docente",
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.PROTECT,
        related_name="asignaciones",
        verbose_name="Curso",
    )
    asignatura = models.ForeignKey(
        Asignatura,
        on_delete=models.PROTECT,
        related_name="asignaciones",
        verbose_name="Asignatura",
    )
    bloque = models.ForeignKey(
        BloqueHorario,
        on_delete=models.PROTECT,
        related_name="asignaciones",
        verbose_name="Bloque horario",
    )
    dia = models.CharField("Día", max_length=15, choices=DIAS_SEMANA)

    class Meta:
        verbose_name = "Asignación horaria"
        verbose_name_plural = "Asignaciones horarias"
        ordering = ["bloque__numero", "dia"]
        constraints = [
            models.UniqueConstraint(
                fields=["docente", "dia", "bloque"],
                name="unica_asignacion_docente_dia_bloque",
                violation_error_message=(
                    "Este docente ya tiene una clase asignada en ese mismo día y bloque horario."
                ),
            )
        ]

    def __str__(self):
        nombre = self.docente.get_full_name() or self.docente.username
        return f"{nombre} - {self.dia} {self.bloque} ({self.curso} / {self.asignatura})"
