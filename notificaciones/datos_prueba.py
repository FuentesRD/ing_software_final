"""Notificaciones de demostración vinculadas a préstamos reales."""

from django.db import transaction

from multas.datos_prueba import MARCA
from notificaciones.models import Notificacion
from prestamos.datos_prueba import USUARIOS_LECTORES
from prestamos.models import Prestamo


@transaction.atomic
def cargar():
    generales = 0
    avisos_vencidos = 0

    prestamos_demo = Prestamo.objects.filter(
        observaciones=MARCA
    ).select_related("usuario", "ejemplar__libro")

    for prestamo in prestamos_demo:
        _, creado = Notificacion.objects.get_or_create(
            usuario=prestamo.usuario,
            tipo=Notificacion.Tipo.GENERAL,
            mensaje=(
                f"DEMO: consulta la multa del préstamo "
                f"{prestamo.pk} de «{prestamo.ejemplar.libro}»."
            ),
        )
        generales += int(creado)

    # Recordatorio de un préstamo que realmente sigue vencido.
    vencido = Prestamo.objects.filter(
        estado=Prestamo.Estado.VENCIDO,
        usuario__username__in=USUARIOS_LECTORES,
    ).select_related(
        "usuario", "ejemplar__libro"
    ).order_by("pk").first()

    if vencido:
        _, creado = Notificacion.objects.get_or_create(
            usuario=vencido.usuario,
            tipo=Notificacion.Tipo.VENCIDO,
            mensaje=(
                f"DEMO: el préstamo {vencido.pk} "
                f"de «{vencido.ejemplar.libro}» está vencido."
            ),
        )
        avisos_vencidos += int(creado)

    return {
        "generales": generales,
        "vencidos": avisos_vencidos,
    }
