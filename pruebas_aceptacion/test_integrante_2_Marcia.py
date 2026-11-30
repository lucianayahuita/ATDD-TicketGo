"""
INTEGRANTE 2 — Marcia: pruebas de aceptación (ATDD) — 5 pruebas

FLUJO / PROCESO PROBADO: Consulta de eventos y compras, y control del límite
de entradas por comprador.

HISTORIA DE USUARIO:
  Como comprador, quiero consultar los eventos disponibles y mi historial de
  compras, y adquirir entradas respetando el límite permitido, para encontrar
  eventos y gestionar mis compras desde la plataforma.

Casos de prueba de origen: 31, 32, 33, 34 y 35 (RF-07, RF-08 y RF-09).
Las pruebas usan autenticación y datos reales; requieren REAL_BUYER_EMAIL y
REAL_BUYER_PASSWORD.
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
#   Caso de prueba (Entregable #2): Caso 31 — Visualizar eventos disponibles
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaEventosDisponibles_debeVerSuInformacion(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/eventos")
    wait.until(
        lambda pagina: pagina.find_elements(By.CSS_SELECTOR, ".evento-card")
        or pagina.find_elements(By.CSS_SELECTOR, ".empty-state h3")
    )
    tarjetas = driver.find_elements(By.CSS_SELECTOR, ".evento-card")
    hay_eventos = bool(tarjetas)
    mensaje_vacio = ""
    nombre_evento = ""
    nombre_detalle = ""

    if hay_eventos:
        tarjeta = tarjetas[0]
        nombre_evento = tarjeta.find_element(
            By.CSS_SELECTOR, ".card-title"
        ).text.strip()
        tarjeta.find_element(By.CSS_SELECTOR, "a.btn-detalle").click()
        wait.until(EC.url_contains("/dashboard/evento/"))
        detalle = wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, ".detalle-contenido")
            )
        )
        nombre_detalle = detalle.find_element(By.TAG_NAME, "h2").text.strip()
    else:
        mensaje_vacio = driver.find_element(
            By.CSS_SELECTOR, ".empty-state h3"
        ).text.strip()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (hay_eventos and bool(nombre_evento) and nombre_detalle == nombre_evento) or (
        not hay_eventos and bool(mensaje_vacio)
    )


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 2
#   Caso de prueba (Entregable #2): Caso 32 — Catálogo de eventos
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaElCatalogo_debeMostrarLosEventosRealesDisponibles(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/eventos")
    wait.until(
        lambda pagina: pagina.find_elements(By.CSS_SELECTOR, ".evento-card")
        or pagina.find_elements(By.CSS_SELECTOR, ".empty-state h3")
    )
    tarjetas = driver.find_elements(By.CSS_SELECTOR, ".evento-card")
    titulos = [
        tarjeta.find_element(By.CSS_SELECTOR, ".card-title").text.strip()
        for tarjeta in tarjetas
    ]
    enlaces = [
        tarjeta.find_element(By.CSS_SELECTOR, "a.btn-detalle").get_attribute("href")
        for tarjeta in tarjetas
    ]
    mensaje_vacio = ""
    if not tarjetas:
        mensaje_vacio = driver.find_element(
            By.CSS_SELECTOR, ".empty-state h3"
        ).text.strip()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (bool(tarjetas) and all(titulos) and all(enlaces)) or (
        not tarjetas and bool(mensaje_vacio)
    )


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 3
#   Caso de prueba (Entregable #2): Caso 33 — Consultar historial de compras
#   Pasos:
#     1. Iniciar sesión con la cuenta real de Comprador.
#     2. Abrir el historial y seleccionar una compra existente.
#     3. Verificar el detalle y cerrar para regresar al historial.
#   Resultado esperado: El detalle corresponde a la compra seleccionada y el
#   listado vuelve a quedar visible al cerrar el detalle.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorTieneCompras_debeConsultarSuHistorialYDetalles(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN: iniciar sesión con un comprador real *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA: abrir una compra real y regresar al historial *********
    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    compra = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".compra-card"))
    )
    nombre_compra = compra.find_element(
        By.CSS_SELECTOR, ".compra-title"
    ).text
    importe_compra = compra.find_element(
        By.CSS_SELECTOR, ".compra-amount"
    ).text
    compra.click()
    detalle = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-content"))
    )
    nombre_evento_detalle = detalle.find_element(
        By.CSS_SELECTOR, ".detalle-evento-nombre"
    ).text
    texto_detalle = detalle.text
    detalle.find_element(
        By.XPATH, ".//button[normalize-space()='Cerrar']"
    ).click()
    placeholder = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".detalle-placeholder"))
    )
    historial_visible = bool(
        driver.find_elements(By.CSS_SELECTOR, ".compra-card")
    )

    # ********* 3) ASSERT: verificar el detalle y el regreso al historial *********
    assert nombre_compra.strip()
    assert nombre_evento_detalle == nombre_compra
    assert importe_compra in texto_detalle
    assert "Tipo:" in texto_detalle
    assert "Total pagado:" in texto_detalle
    assert placeholder.is_displayed()
    assert historial_visible


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 4
#   Caso de prueba (Entregable #2): Caso 34 — Historial de compras
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorAbreSuHistorial_debeMostrarElEstadoRealDeSusCompras(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/mis-compras")
    wait.until(
        lambda pagina: pagina.find_elements(By.CSS_SELECTOR, ".compra-card")
        or pagina.find_elements(By.CSS_SELECTOR, ".compras-empty h3")
    )
    compras = driver.find_elements(By.CSS_SELECTOR, ".compra-card")
    mensaje_vacio = driver.find_elements(
        By.CSS_SELECTOR, ".compras-empty h3"
    )
    conteo_compras = len(compras)
    estado_vacio_visible = bool(mensaje_vacio) and mensaje_vacio[0].is_displayed()
    primera_compra_visible = bool(compras) and compras[0].is_displayed()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert (
        conteo_compras > 0
        and primera_compra_visible
        and not estado_vacio_visible
    ) or (conteo_compras == 0 and estado_vacio_visible)


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 5
#   Caso de prueba (Entregable #2): Caso 35 — Límite de cinco asientos
#   Pasos:
#     1. Iniciar sesión con la cuenta real de Comprador.
#     2. Abrir "El lago de los cisnes 2" y seleccionar seis asientos.
#     3. Verificar el mensaje de límite, sin completar la compra.
#   Resultado esperado: Al intentar seleccionar más de cinco asientos se muestra
#   un error y no se inicia la compra.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoCompradorConsultaUnEvento_debeRespetarLaDisponibilidadRealDeEntradas(
    driver, wait, iniciar_sesion_real
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    iniciar_sesion_real()

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.get(f"{BASE_URL}/dashboard/eventos")
    # Se espera a que la tarjeta del evento esté cargada (el catálogo puede
    # tardar si hay muchos eventos); si no aparece, se continúa y el assert
    # final informa que no se encontró.
    try:
        wait.until(
            lambda pagina: any(
                "el lago de los cisnes 2" in tarjeta.text.casefold()
                for tarjeta in pagina.find_elements(By.CSS_SELECTOR, ".evento-card")
            )
        )
    except TimeoutException:
        pass
    tarjetas = driver.find_elements(By.CSS_SELECTOR, ".evento-card")
    tarjeta_evento = next(
        (
            tarjeta
            for tarjeta in tarjetas
            if "el lago de los cisnes 2"
            in tarjeta.find_element(
                By.CSS_SELECTOR, ".card-title"
            ).text.casefold()
        ),
        None,
    )
    cantidad_asientos_disponibles = 0
    mensaje_limite = ""

    if tarjeta_evento:
        enlaces_detalle = tarjeta_evento.find_elements(
            By.CSS_SELECTOR, "a.btn-detalle"
        )
        if enlaces_detalle:
            enlaces_detalle[0].click()
            wait.until(EC.url_contains("/dashboard/evento/"))
            tipos_entrada = wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, ".tipos-entrada"))
            )
            # Si la admisión anterior a la cola virtual venció (más de 15 min
            # desde la última ejecución), el primer clic recibe "tiempo expirado"
            # y no abre el mapa; el sistema libera la admisión y el segundo clic
            # vuelve a admitir al comprador. Por eso se intenta hasta 2 veces.
            for _intento in range(2):
                driver.find_element(
                    By.XPATH,
                    "//div[contains(@class,'tipos-entrada')]"
                    "//button[normalize-space()='Seleccionar Asientos']",
                ).click()
                try:
                    WebDriverWait(driver, 10).until(
                        EC.visibility_of_element_located(
                            (By.CSS_SELECTOR, "button.seat.available")
                        )
                    )
                    break
                except TimeoutException:
                    continue
            wait.until(
                EC.visibility_of_element_located(
                    (By.CSS_SELECTOR, "button.seat.available")
                )
            )
            asientos_disponibles = driver.find_elements(
                By.CSS_SELECTOR, "button.seat.available"
            )
            cantidad_asientos_disponibles = len(asientos_disponibles)
            for asiento in asientos_disponibles[:6]:
                asiento.click()
            alerta = wait.until(EC.alert_is_present())
            mensaje_limite = alerta.text
            alerta.accept()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert tarjeta_evento is not None, "No se encontró El lago de los cisnes 2"
    assert cantidad_asientos_disponibles >= 6
    assert mensaje_limite == "Puedes seleccionar máximo 5 asientos a la vez."
