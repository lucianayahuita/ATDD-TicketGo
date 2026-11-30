"""
INTEGRANTE 1 — Ariana: pruebas de aceptación (ATDD) — 5 pruebas

FLUJO: Búsqueda, ordenamiento y filtrado de eventos (rol Comprador).

Ejecutar solo este archivo:
    pytest pruebas_aceptacion/test_integrante_1_Ariana.py -s
"""

import re

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import BASE_URL, CUENTAS


TARJETA_EVENTO = "article.evento-card-comprador"
TARJETA_RECOMENDACION = "article.evento-card-recomendaciones"


def _iniciar_sesion(driver, wait, rol):
    email, password = CUENTAS[rol]
    driver.get(f"{BASE_URL}/login")

    wait.until(
        EC.visibility_of_element_located((By.NAME, "email"))
    ).send_keys(email)
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait.until(EC.url_contains("/dashboard"))
    assert "/dashboard" in driver.current_url


def _nombres_eventos(driver):
    return [
        tarjeta.find_element(By.CSS_SELECTOR, ".card-title").text.strip()
        for tarjeta in driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO)
    ]


def _precios_eventos(driver):
    precios = []

    for tarjeta in driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO):
        elementos = tarjeta.find_elements(By.CSS_SELECTOR, ".precio strong")
        if elementos:
            coincidencia = re.search(r"\d+(?:[.,]\d+)?", elementos[0].text)
            if coincidencia:
                precios.append(float(coincidencia.group(0).replace(",", ".")))

    return precios


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 1
# Historia de Usuario: Como comprador quiero buscar eventos por su nombre
#                      para encontrar rápidamente el evento que me interesa.
# Prueba de Aceptación / Caso de Prueba 16: Buscar eventos por nombre.
# Resultado Esperado: Solo se muestran los eventos cuyo nombre contiene
#                     el texto buscado.
#
# Ejecutar:  pytest pruebas_aceptacion/test_integrante_1_Ariana.py -k cuandoCompradorBuscaPorNombre -s
# ******************************************************************************
def cuandoCompradorBuscaPorNombreDebeMostrarEventosCoincidentes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    tarjetas = wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )
    assert tarjetas, "No hay eventos disponibles para buscar."

    nombre = tarjetas[0].find_element(
        By.CSS_SELECTOR, ".card-title"
    ).text.strip()
    assert nombre, "El primer evento no tiene nombre visible."

    # 2) LÓGICA
    busqueda = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[placeholder="Nombre, ubicación o categoría..."]',
            )
        )
    )
    busqueda.send_keys(nombre)

    wait.until(
        lambda navegador: (
            _nombres_eventos(navegador)
            and all(nombre.lower() in resultado.lower()
                    for resultado in _nombres_eventos(navegador))
        )
    )

    # 3) VERIFICACIÓN
    resultados = _nombres_eventos(driver)
    assert resultados, "La búsqueda no mostró eventos."
    assert all(nombre.lower() in resultado.lower() for resultado in resultados)


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 2
# Historia de Usuario: Como comprador quiero buscar eventos por ciudad
#                      para ver solo los eventos que se realizan donde estoy.
# Prueba de Aceptación / Caso de Prueba 17: Buscar eventos por ciudad.
# Resultado Esperado: Solo se muestran los eventos que corresponden a la
#                     ciudad buscada ("La Paz").
#
# Ejecutar:  pytest pruebas_aceptacion/test_integrante_1_Ariana.py -k cuandoCompradorBuscaPorCiudad -s
# ******************************************************************************
def cuandoCompradorBuscaPorCiudadDebeMostrarEventosCoincidentes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    tarjetas = wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )
    assert tarjetas, "No hay eventos disponibles para buscar."

    # Ciudad del criterio de aceptación. Debe existir en eventos publicados.
    ciudad = "La Paz"
    assert any(ciudad.lower() in tarjeta.text.lower() for tarjeta in tarjetas), (
        f"No hay eventos publicados que muestren la ciudad '{ciudad}'."
    )

    # 2) LÓGICA
    busqueda = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[placeholder="Nombre, ubicación o categoría..."]',
            )
        )
    )
    busqueda.clear()
    busqueda.send_keys(ciudad)

    def resultados_corresponden_a_ciudad(navegador):
        resultados = navegador.find_elements(
            By.CSS_SELECTOR, TARJETA_EVENTO
        )
        return resultados and all(
            ciudad.lower() in tarjeta.text.lower()
            for tarjeta in resultados
        )

    wait.until(resultados_corresponden_a_ciudad)

    # 3) VERIFICACIÓN
    resultados = driver.find_elements(By.CSS_SELECTOR, TARJETA_EVENTO)
    assert resultados, f"No se encontraron eventos para la ciudad '{ciudad}'."
    assert all(ciudad.lower() in tarjeta.text.lower() for tarjeta in resultados), (
        f"Se mostraron eventos que no corresponden a '{ciudad}'."
    )


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 3
# Historia de Usuario: Como comprador quiero ordenar los eventos por precio
#                      para comparar opciones según mi presupuesto.
# Prueba de Aceptación / Caso de Prueba 19: Ordenar eventos por precio ascendente y descendente.
# Resultado Esperado: Los eventos se muestran de menor a mayor precio y luego
#                     de mayor a menor precio.
#
# Ejecutar:  pytest pruebas_aceptacion/test_integrante_1_Ariana.py -k cuandoCompradorOrdenaPorPrecio -s
# ******************************************************************************
def cuandoCompradorOrdenaPorPrecioDebeVerAmbosOrdenes(driver, wait):
    # 1) PREPARACIÓN
    _iniciar_sesion(driver, wait, "comprador")
    driver.get(f"{BASE_URL}/dashboard/eventos")

    wait.until(
        EC.visibility_of_all_elements_located((By.CSS_SELECTOR, TARJETA_EVENTO))
    )

    selector_css = ".explorar-filtros .filtro-grupo:nth-child(3) select"

    # 2) LÓGICA — menor a mayor
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_value("precio_asc")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.get_attribute("value") == "precio_asc"
    )
    precios_asc = _precios_eventos(driver)

    # 2) LÓGICA — mayor a menor
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_value("precio_desc")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.get_attribute("value") == "precio_desc"
    )
    precios_desc = _precios_eventos(driver)

    # 3) VERIFICACIÓN
    assert len(precios_asc) >= 2, "Se necesitan al menos dos eventos con precio."
    assert precios_asc == sorted(precios_asc), (
        f"Orden ascendente incorrecto: {precios_asc}"
    )

    assert len(precios_desc) >= 2, "Se necesitan al menos dos eventos con precio."
    assert precios_desc == sorted(precios_desc, reverse=True), (
        f"Orden descendente incorrecto: {precios_desc}"
    )



# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 4
# Historia de Usuario: Como comprador quiero filtrar los eventos por categoría
#                      para ver solo los eventos de música.
# Prueba de Aceptación / Caso de Prueba 23: Filtrar eventos por la categoría "Música".
# Resultado Esperado: Solo se muestran eventos de la categoría "Música".
#
# Ejecutar:  pytest pruebas_aceptacion/test_integrante_1_Ariana.py -k cuandoCompradorFiltraPorCategoriaMusica -s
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


# ******************************************************************************
# PRUEBA DE ACEPTACIÓN 5
# Historia de Usuario: Como comprador quiero filtrar los eventos por categoría
#                      para ver solo los eventos de arte.
# Prueba de Aceptación / Caso de Prueba 24: Filtrar eventos por la categoría "Arte".
# Resultado Esperado: Solo se muestran eventos de la categoría "Arte".
#
# Ejecutar:  pytest pruebas_aceptacion/test_integrante_1_Ariana.py -k cuandoCompradorFiltraPorCategoriaArte -s
# ******************************************************************************
def cuandoCompradorFiltraPorCategoriaArteDebeVerSoloEventosDeArte(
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

    # 2) LÓGICA — seleccionar "Arte" en el desplegable de Categoría
    Select(wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, selector_css))
    )).select_by_visible_text("Arte")

    wait.until(
        lambda navegador: Select(
            navegador.find_element(By.CSS_SELECTOR, selector_css)
        ).first_selected_option.text.strip() == "Arte"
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
                    (c or "").strip().casefold() == "arte"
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
    assert categorias, "No hay eventos publicados de la categoría Arte."
    for categoria in categorias:
        assert categoria, "Una tarjeta no muestra la categoría del evento."
        assert categoria.strip().casefold() == "arte", (
            f"Se mostró un evento de otra categoría: {categoria!r}"
        )


