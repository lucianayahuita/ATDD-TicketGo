"""
INTEGRANTE 2 — Marcia: prueba de aceptación 5 de 5
FLUJO: Exploración de eventos, historial de compras y selección de asientos (rol Comprador).

Ejecutar solo esta prueba:
    pytest pruebas_aceptacion/marcia/test_marcia_05_limite_asientos.py -v -s
"""
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import BASE_URL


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
