from django.core.exceptions import ValidationError

from multas.models import Multa
from multas.services import registrar_devolucion, registrar_perdida_o_danio
from multas.tests import BaseMultas


class RegresionesMultasTests(BaseMultas):

    def test_no_permitir_danio_duplicado(self):
        prestamo = self.prestamo_activo()

        registrar_devolucion(prestamo, self.bibliotecario)

        registrar_perdida_o_danio(
            prestamo, Multa.Motivo.DANIO,
            "120.00", self.bibliotecario
        )

        with self.assertRaises(ValidationError):
            registrar_perdida_o_danio(
                prestamo, Multa.Motivo.DANIO,
                "120.00", self.bibliotecario
            )

        self.assertEqual(
            Multa.objects.filter(
                prestamo=prestamo,
                motivo=Multa.Motivo.DANIO
            ).count(),
            1
        )

from django.urls import reverse
from multas.models import Pago
from multas.services import registrar_pago


class RegresionesPagoTests(BaseMultas):

    def test_no_permitir_folio_duplicado(self):
        multa1 = self.multa()
        multa2 = self.multa()

        registrar_pago(
            multa1, "30.00", Pago.Metodo.EFECTIVO,
            "R-DUP-001", self.bibliotecario
        )

        with self.assertRaises(ValidationError):
            registrar_pago(
                multa2, "20.00", Pago.Metodo.EFECTIVO,
                "R-DUP-001", self.bibliotecario
            )

        self.assertEqual(
            Pago.objects.filter(folio_recibo="R-DUP-001").count(),
            1
        )

    def test_folio_duplicado_no_provoca_error_500(self):
        multa1 = self.multa()
        multa2 = self.multa()

        registrar_pago(
            multa1, "30.00", Pago.Metodo.EFECTIVO,
            "R-DUP-WEB", self.bibliotecario
        )

        self.client.force_login(self.bibliotecario)

        respuesta = self.client.post(
            reverse("multas:registrar_pago", args=[multa2.pk]),
            {
                "monto": "20.00",
                "metodo": "EFECTIVO",
                "folio_recibo": "R-DUP-WEB",
            }
        )

        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(
            Pago.objects.filter(folio_recibo="R-DUP-WEB").count(),
            1
        )

    def test_no_permitir_pago_mayor_al_saldo(self):
        multa = self.multa("100.00")

        registrar_pago(
            multa, "80.00", Pago.Metodo.EFECTIVO,
            "R-PARCIAL-1", self.bibliotecario
        )

        with self.assertRaises(ValidationError):
            registrar_pago(
                multa, "30.00", Pago.Metodo.EFECTIVO,
                "R-PARCIAL-2", self.bibliotecario
            )

        self.assertEqual(
            Pago.objects.filter(multa=multa).count(),
            1
        )

from multas.services import condonar_multa


class RegresionesCondonacionTests(BaseMultas):

    def test_no_condonar_multa_pagada_con_objeto_desactualizado(self):
        multa = self.multa("100.00")

        registrar_pago(
            multa,
            "100.00",
            Pago.Metodo.EFECTIVO,
            "R-PAGO-ANTES",
            self.bibliotecario,
        )

        with self.assertRaises(ValidationError):
            condonar_multa(
                multa,
                "Corrección administrativa",
                self.bibliotecario,
            )

        multa.refresh_from_db()
        self.assertEqual(multa.estado, Multa.Estado.PAGADA)
