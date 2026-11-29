"""Datos de demostración del paquete D: multas y pagos."""

import logging

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from multas.models import Multa, Pago
from multas.services import (
    condonar_multa,
    registrar_devolucion,
    registrar_pago,
)
from prestamos.datos_prueba import (
    USUARIOS_LECTORES,
    USUARIO_BIBLIOTECARIO,
)
from prestamos.models import Prestamo

MARCA = "DEMO_MULTAS_2026"
logger = logging.getLogger(__name__)


@transaction.atomic
def cargar():
    resultado = {
        "pendientes": 0,
        "pagadas": 0,
        "condonadas": 0,
        "pagos": 0,
    }

    # No repetir los registros de demostración.
    if Prestamo.objects.filter(observaciones=MARCA).exists():
        return resultado

    bibliotecario = get_user_model().objects.filter(
        username=USUARIO_BIBLIOTECARIO,
        tipo_usuario="BIBLIOTECARIO",
    ).first()

    if bibliotecario is None:
        logger.warning("Multas: falta el bibliotecario de prueba.")
        return resultado

    # Utilizar solo préstamos vencidos de usuarios de prueba.
    candidatos = Prestamo.objects.filter(
        estado=Prestamo.Estado.VENCIDO,
        fecha_vencimiento__lt=timezone.localdate(),
        usuario__username__in=USUARIOS_LECTORES,
        observaciones__isnull=True,
    ).order_by("pk")

    seleccionados = [
        prestamo
        for prestamo in candidatos
        if not Multa.objects.filter(prestamo=prestamo).exists()
    ][:3]

    if len(seleccionados) < 3:
        logger.warning(
            "Multas: se necesitan 3 préstamos vencidos sin multas; hay %s.",
            len(seleccionados),
        )
        return resultado

    for indice, prestamo in enumerate(seleccionados):
        Prestamo.objects.filter(pk=prestamo.pk).update(
            observaciones=MARCA
        )

        # Servicio real: devuelve el libro y genera su multa.
        multa = registrar_devolucion(prestamo, bibliotecario)

        if multa is None:
            raise RuntimeError(
                "La devolución no generó multa. "
                "Se revirtieron los cambios."
            )

        if indice == 0:
            # Ejemplo de multa pendiente.
            resultado["pendientes"] += 1

        elif indice == 1:
            # Ejemplo de multa pagada.
            registrar_pago(
                multa,
                multa.monto,
                Pago.Metodo.EFECTIVO,
                "DEMO-MULTAS-2026-001",
                bibliotecario,
            )
            resultado["pagadas"] += 1
            resultado["pagos"] += 1

        else:
            # Ejemplo de multa condonada.
            condonar_multa(
                multa,
                "Condonación de demostración académica "
                "(datos ficticios).",
                bibliotecario,
            )
            resultado["condonadas"] += 1

    return resultado
