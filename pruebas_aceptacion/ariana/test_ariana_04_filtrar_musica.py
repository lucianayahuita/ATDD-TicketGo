"""
INTEGRANTE 1 — Ariana: prueba de aceptación 4 de 5
FLUJO: Búsqueda, ordenamiento y filtrado de eventos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/ariana/test_ariana_04_filtrar_musica.py -v -s
"""
import re
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from conftest import BASE_URL, CUENTAS

from utilidades_ariana import (
    TARJETA_EVENTO,
    TARJETA_RECOMENDACION,
    _iniciar_sesion,
    _nombres_eventos,
    _precios_eventos,
)


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 4
# Historia de Usuario: Como comprador quiero filtrar los eventos por categoría
#                      para ver solo los eventos de música.
# Prueba de Aceptación / Caso de Prueba 23: Filtrar eventos por la categoría "Música".
# Resultado Esperado: Solo se muestran eventos de la categoría "Música".
#
# Ejecutar:  pytest pruebas_aceptacion/ariana/test_ariana_04_filtrar_musica.py -s
# ******************************************************************************
def cuandoCompradorFiltraPorCategoriaMusicaDebeVerSoloEventosDeMusica(
    driver, wait
):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )

    # El filtro "Categoría" es el 2.º grupo de la barra de filtros.
    selector_css = ".explorar-filtros .filtro-grupo:nth-child(2) select"
    selector_tarjetas = ".eventos-grid-comprador .evento-card-wrapper"

    # 2) LÓGICA — seleccionar "Música" en el desplegable de Categoría
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_visible_text("Música")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.text.strip() == "Música"
    )

    # Categoría de cada tarjeta, leída del atributo title de su insignia.
    def categorias_eventos(navegador):
        return navegador.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]))
                .map(function (tarjeta) {
                    var insignia = tarjeta.querySelector('.card-category-badge');
                    return insignia ? insignia.getAttribute('title') : null;
                });
            """,
            selector_tarjetas,
        )

    # Esperar a que la lista ya esté filtrada (o aparezca el estado vacío).
    wait.until(
        lambda navegador: (
            (
                categorias_eventos(navegador)
                and all(
                    (c or "").strip().casefold() == "música"
                    for c in categorias_eventos(navegador)
                )
            )
            or navegador.find_elements(
                By.CSS_SELECTOR, ".explorar-eventos .empty-state"
            )
        )
    )
    categorias = categorias_eventos(driver)

    # 3) VERIFICACIÓN
    assert categorias, "No hay eventos publicados de la categoría Música."
    for categoria in categorias:
        assert categoria, "Una tarjeta no muestra la categoría del evento."
        assert categoria.strip().casefold() == "música", (
            f"Se mostró un evento de otra categoría: {categoria!r}"
        )
