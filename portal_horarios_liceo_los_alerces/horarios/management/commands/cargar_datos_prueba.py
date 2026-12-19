"""Carga datos ficticios base (cursos, asignaturas, bloques y docentes de prueba).

Uso:
    python manage.py cargar_datos_prueba

Solicita una contraseña de prueba por consola para las cuentas ficticias
sin guardar contraseñas en el código fuente.
"""
from datetime import time
from getpass import getpass
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from horarios.models import Asignacion, Asignatura, BloqueHorario, Curso


class Command(BaseCommand):
    help = "Carga cursos, asignaturas, bloques y dos horarios docentes ficticios para pruebas."

    def handle(self, *args, **options):
        # 1. Crear cursos ficticios
        cursos_nombres = ["1° Medio A", "1° Medio B", "2° Medio A", "3° Medio A"]
        cursos = {}
        for nombre in cursos_nombres:
            obj, _ = Curso.objects.get_or_create(nombre=nombre)
            cursos[nombre] = obj

        # 2. Crear asignaturas ficticias
        asig_nombres = ["Matemática", "Física", "Lenguaje", "Historia"]
        asignaturas = {}
        for nombre in asig_nombres:
            obj, _ = Asignatura.objects.get_or_create(nombre=nombre)
            asignaturas[nombre] = obj

        # 3. Crear bloques horarios predefinidos
        bloques_def = [
            (1, time(8, 0), time(9, 30)),
            (2, time(9, 45), time(11, 15)),
            (3, time(11, 30), time(13, 0)),
            (4, time(14, 0), time(15, 30)),
        ]
        bloques = {}
        for num, ini, fin in bloques_def:
            obj, _ = BloqueHorario.objects.get_or_create(
                numero=num, defaults={"hora_inicio": ini, "hora_fin": fin}
            )
            bloques[num] = obj

        self.stdout.write(self.style.SUCCESS("Catálogos base creados (cursos, asignaturas y bloques)."))

        # 4. Pedir clave temporal de prueba para las dos cuentas docentes ficticias
        clave_prueba = getpass("Ingrese una contraseña temporal para los 2 docentes ficticios de prueba: ").strip()
        if not clave_prueba:
            self.stdout.write(
                self.style.WARNING(
                    "No se ingresó contraseña. Solo se cargaron los catálogos; "
                    "puede crear los docentes manualmente desde /admin/."
                )
            )
            return

        doc1, _ = User.objects.get_or_create(
            username="cmorales",
            defaults={"first_name": "Camila", "last_name": "Morales", "is_staff": False},
        )
        doc1.set_password(clave_prueba)
        doc1.save()

        doc2, _ = User.objects.get_or_create(
            username="jperez",
            defaults={"first_name": "Javier", "last_name": "Pérez", "is_staff": False},
        )
        doc2.set_password(clave_prueba)
        doc2.save()

        # 5. Asignaciones ficticias diferenciadas para cada docente
        asignaciones_camila = [
            ("Lunes", 1, "1° Medio A", "Matemática"),
            ("Lunes", 3, "2° Medio A", "Matemática"),
            ("Miércoles", 2, "1° Medio B", "Matemática"),
            ("Jueves", 1, "3° Medio A", "Física"),
            ("Viernes", 2, "1° Medio A", "Matemática"),
        ]
        for dia, num_bloque, curso_nom, asig_nom in asignaciones_camila:
            Asignacion.objects.get_or_create(
                docente=doc1,
                dia=dia,
                bloque=bloques[num_bloque],
                defaults={"curso": cursos[curso_nom], "asignatura": asignaturas[asig_nom]},
            )

        asignaciones_javier = [
            ("Lunes", 2, "1° Medio B", "Historia"),
            ("Martes", 1, "2° Medio A", "Lenguaje"),
            ("Martes", 4, "3° Medio A", "Historia"),
            ("Jueves", 2, "1° Medio A", "Lenguaje"),
        ]
        for dia, num_bloque, curso_nom, asig_nom in asignaciones_javier:
            Asignacion.objects.get_or_create(
                docente=doc2,
                dia=dia,
                bloque=bloques[num_bloque],
                defaults={"curso": cursos[curso_nom], "asignatura": asignaturas[asig_nom]},
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Listo. Se crearon los docentes ficticios 'cmorales' (Camila Morales) "
                "y 'jperez' (Javier Pérez) con sus respectivos horarios."
            )
        )
