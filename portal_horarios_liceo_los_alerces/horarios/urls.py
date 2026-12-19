from django.urls import path
from . import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("login/", views.iniciar_sesion, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("horario/", views.mi_horario, name="mi_horario"),
    path("horario/exportar/", views.exportar_horario_excel, name="exportar_horario"),
]
