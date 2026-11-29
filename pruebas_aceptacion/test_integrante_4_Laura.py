"""
INTEGRANTE 4 — Laura Yackelin Pérez Estrada: pruebas de aceptación (ATDD)

FLUJO / PROCESO PROBADO:
  Gestión de eventos, validación de formularios, tipos de entrada y gestión
  administrativa de compradores.

CASOS FUNCIONALES APROBADOS DEL ENTREGABLE 2:
  - Caso 62 — LAU-RF22-02 — Rechazar campos obligatorios vacíos.
  - Caso 63 — LAU-RF22-03 — Editar evento propio.
  - Caso 68 — LAU-RF24-01 — Crear tipo de entrada válido.
  - Caso 70 — LAU-RF25-01 — Cancelar evento sin ventas.
  - Caso 75 — LAU-RF30-01 — Suspender y reactivar comprador.

Las pruebas recorren TicketGo con Selenium y Chrome. No usan mocks, respuestas
HTTP falsas ni acceso directo a la base de datos.
"""

from datetime import date, timedelta
from uuid import uuid4

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL, CUENTAS


def _nombre_unico(prefijo):
    """Genera un nombre menor a 100 caracteres para evitar colisiones al repetir."""
    return f"{prefijo} {uuid4().hex[:8]}"


def _iniciar_sesion_promotor(driver, wait):
    email, password = CUENTAS["promotor"]
    driver.get(f"{BASE_URL}/login")

    wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".role-card.promotor"))
    ).click()
    campo_email = wait.until(EC.visibility_of_element_located((By.NAME, "email")))
    campo_email.clear()
    campo_email.send_keys(email)
    campo_password = driver.find_element(By.NAME, "password")
    campo_password.clear()
    campo_password.send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.url_contains("/dashboard"))


def _aceptar_alerta(driver, wait):
    alerta = wait.until(EC.alert_is_present())
    texto = alerta.text
    alerta.accept()
    return texto


def _crear_evento_real(driver, wait, nombre, capacidad=100):
    """Crea un evento publicado desde el formulario real y devuelve sus datos."""
    fecha = date.today() + timedelta(days=120)
    fecha_evento = fecha.isoformat()
    driver.get(f"{BASE_URL}/dashboard/crear-evento")

    wait.until(EC.visibility_of_element_located((By.NAME, "nombre"))).send_keys(nombre)
    driver.find_element(By.NAME, "descripcion").send_keys(
        "Evento controlado para pruebas de aceptación automatizadas de Laura."
    )
    campo_fecha = driver.find_element(By.NAME, "fecha")
    campo_fecha.send_keys(fecha.strftime("%m/%d/%Y"))
    wait.until(lambda _driver: campo_fecha.get_attribute("value") == fecha_evento)
    driver.find_element(By.NAME, "hora").send_keys("19:30")

    selector_categoria = Select(
        wait.until(EC.presence_of_element_located((By.NAME, "categoria")))
    )
    wait.until(lambda _driver: len(selector_categoria.options) > 1)
    try:
        selector_categoria.select_by_visible_text("Música")
    except Exception:
        selector_categoria.select_by_index(1)

    driver.find_element(By.NAME, "ubicacion").send_keys("Auditorio ATDD Laura")
    driver.find_element(By.NAME, "direccion").send_keys("Avenida Pruebas 123")
    driver.find_element(By.NAME, "ciudad").send_keys("La Paz")
    driver.find_element(By.NAME, "capacidad").send_keys(str(capacidad))
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-guardar"))).click()

    texto_alerta = _aceptar_alerta(driver, wait)
    wait.until(EC.url_contains("/dashboard/mis-eventos"))
    tarjeta = _buscar_tarjeta_evento(driver, wait, nombre)
    return {
        "nombre": nombre,
        "fecha": fecha_evento,
        "capacidad": capacidad,
        "alerta": texto_alerta,
        "tarjeta": tarjeta,
    }


def _buscar_tarjeta_evento(driver, wait, nombre):
    driver.get(f"{BASE_URL}/dashboard/mis-eventos")
    buscador = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Buscar por nombre o ubicación...']")
        )
    )
    buscador.clear()
    buscador.send_keys(nombre)
    xpath = (
        "//div[contains(@class,'evento-card')]"
        f"[.//h3[normalize-space()=\"{nombre}\"]][1]"
    )
    return wait.until(EC.visibility_of_element_located((By.XPATH, xpath)))


def _iniciar_sesion_admin(driver, wait):
    email, password = CUENTAS["superadmin"]
    driver.get(f"{BASE_URL}/admin/login")
    campo_email = wait.until(EC.visibility_of_element_located((By.NAME, "email")))
    campo_email.clear()
    campo_email.send_keys(email)
    campo_password = driver.find_element(By.NAME, "password")
    campo_password.clear()
    campo_password.send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.url_contains("/admin/dashboard"))


def _abrir_compradores(driver, wait, email_objetivo):
    boton_compradores = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[.//*[normalize-space()='Compradores'] or contains(.,'Compradores')]")
        )
    )
    boton_compradores.click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h1[contains(.,'Compradores')]")))

    buscador = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Buscar por email o nombre...']")
        )
    )
    buscador.clear()
    buscador.send_keys(email_objetivo)
    return wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//tr[.//td[contains(normalize-space(),'{email_objetivo}')]]")
        )
    )


def _reactivar_si_esta_suspendido(driver, wait, email_objetivo):
    fila = _abrir_compradores(driver, wait, email_objetivo)
    if "Suspendido" not in fila.text:
        return fila

    fila.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
    wait.until(EC.alert_is_present()).accept()
    return wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//tr[.//td[contains(normalize-space(),'{email_objetivo}')]]"
                "[contains(.,'Activo')]",
            )
        )
    )


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA 1 — Caso 62 — LAU-RF22-02 — RF-22
# Historia: Como Promotor quiero recibir validaciones claras para no registrar
# eventos incompletos.
# Resultado esperado: el alta no se completa y se identifican todos los campos.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorIntentaCrearEventoVacio_debeMostrarValidacionesYNoCrearEvento(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_sesion_promotor(driver, wait)
    driver.get(f"{BASE_URL}/dashboard/crear-evento")
    wait.until(EC.visibility_of_element_located((By.NAME, "nombre")))
    url_formulario = driver.current_url

    # ********* 2) LÓGICA DE LA PRUEBA *********
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-guardar"))).click()
    mensajes = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".error-mensaje"))
    )
    textos_error = [mensaje.text for mensaje in mensajes if mensaje.text]
    url_despues = driver.current_url

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert url_formulario.endswith("/dashboard/crear-evento")
    assert url_despues.endswith("/dashboard/crear-evento")
    assert len(textos_error) >= 9
    assert any("nombre" in texto.lower() for texto in textos_error)
    assert any("descripción" in texto.lower() for texto in textos_error)
    assert any("capacidad" in texto.lower() for texto in textos_error)


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA 2 — Caso 63 — LAU-RF22-03 — RF-22
# Historia: Como Promotor quiero editar un evento propio y recuperar los cambios.
# Resultado esperado: nombre y ubicación persisten después de recargar la lista.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorEditaEventoPropio_debePersistirNombreYUbicacion(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_sesion_promotor(driver, wait)
    nombre_original = _nombre_unico("ATDD Laura Editar")
    nombre_actualizado = f"{nombre_original} Actualizado"
    ubicacion_actualizada = "Teatro Municipal ATDD Sala B"
    datos_creados = _crear_evento_real(driver, wait, nombre_original)
    tarjeta = datos_creados["tarjeta"]
    enlace_editar = tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']")
    enlace_editar.click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[contains(.,'Editar Evento')]")))
    wait.until(
        lambda _driver: driver.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_original
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    campo_nombre = driver.find_element(By.NAME, "nombre")
    campo_nombre.clear()
    campo_nombre.send_keys(nombre_actualizado)
    campo_ubicacion = driver.find_element(By.NAME, "ubicacion")
    campo_ubicacion.clear()
    campo_ubicacion.send_keys(ubicacion_actualizada)
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-guardar"))).click()
    alerta_actualizacion = _aceptar_alerta(driver, wait)
    wait.until(EC.url_contains("/dashboard/mis-eventos"))

    tarjeta_actualizada = _buscar_tarjeta_evento(driver, wait, nombre_actualizado)
    texto_actualizado = tarjeta_actualizada.text
    driver.refresh()
    tarjeta_recargada = _buscar_tarjeta_evento(driver, wait, nombre_actualizado)
    texto_final = tarjeta_recargada.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in datos_creados["alerta"].lower()
    assert "actualizado exitosamente" in alerta_actualizacion.lower()
    assert nombre_actualizado in texto_actualizado
    assert nombre_actualizado in texto_final
    assert ubicacion_actualizada in texto_final


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA 3 — Caso 68 — LAU-RF24-01 — RF-24
# Historia: Como Promotor quiero crear un tipo de entrada con distribución válida.
# Resultado esperado: la zona Balcón queda visible con 2 x 5 y cupo 10.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorCreaTipoEntradaValido_debeMostrarZonaYCupoConfigurado(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_sesion_promotor(driver, wait)
    nombre_evento = _nombre_unico("ATDD Laura Entradas")
    nombre_zona = _nombre_unico("Balcon ATDD")
    datos_creados = _crear_evento_real(driver, wait, nombre_evento, capacidad=100)
    datos_creados["tarjeta"].find_element(By.CSS_SELECTOR, "a[title='Editar']").click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[contains(.,'Editar Evento')]")))
    wait.until(
        lambda _driver: driver.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_evento
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Zonas y entradas')]") )
    ).click()
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Agregar Zona')]") )
    ).click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h3[contains(.,'Nuevo Tipo de Entrada')]")))

    formulario_modal = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".modal-formulario form"))
    )
    formulario_modal.find_element(By.NAME, "nombre").send_keys(nombre_zona)
    Select(formulario_modal.find_element(By.NAME, "tipoZona")).select_by_value("general")
    formulario_modal.find_element(By.NAME, "descripcion").send_keys("Tipo adicional RF-24")
    formulario_modal.find_element(By.NAME, "precio").send_keys("70")
    formulario_modal.find_element(By.NAME, "filas").send_keys("2")
    formulario_modal.find_element(By.NAME, "asientosPorFila").send_keys("5")
    formulario_modal.find_element(By.XPATH, ".//button[normalize-space()='Crear Tipo']").click()

    tarjeta_zona = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//*[self::div or self::article][.//h4[normalize-space()=\"{nombre_zona}\"]][1]")
        )
    )
    texto_zona = tarjeta_zona.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in datos_creados["alerta"].lower()
    assert nombre_zona in texto_zona
    assert "2 filas" in texto_zona
    assert "5 asientos/fila" in texto_zona
    assert "10 asientos" in texto_zona


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA 4 — Caso 70 — LAU-RF25-01 — RF-25
# Historia: Como Promotor quiero cancelar un evento propio sin ventas.
# Resultado esperado: el evento queda visible en el filtro Cancelados.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorCancelaEventoSinVentas_debeAparecerComoCancelado(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_sesion_promotor(driver, wait)
    nombre_evento = _nombre_unico("ATDD Laura Cancelar")
    datos_creados = _crear_evento_real(driver, wait, nombre_evento)
    tarjeta = datos_creados["tarjeta"]
    ventas_antes = tarjeta.text

    # ********* 2) LÓGICA DE LA PRUEBA *********
    tarjeta.find_element(By.CSS_SELECTOR, "button[title='Cancelar evento']").click()
    wait.until(EC.visibility_of_element_located((By.XPATH, "//h3[contains(.,'Cancelar evento')]")))
    driver.find_element(By.XPATH, "//button[contains(.,'Sí, cancelar evento')]").click()

    mensaje_error = ""
    try:
        alerta_error = WebDriverWait(driver, 2).until(EC.alert_is_present())
        mensaje_error = alerta_error.text
        alerta_error.accept()
    except TimeoutException:
        pass

    tarjeta_cancelada = _buscar_tarjeta_evento(driver, wait, nombre_evento)
    texto_cancelado = tarjeta_cancelada.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "0/100" in ventas_antes
    assert mensaje_error == ""
    assert nombre_evento in texto_cancelado
    assert "Cancelado" in texto_cancelado


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA 5 — Caso 75 — LAU-RF30-01 — RF-30
# Historia: Como Administrador quiero suspender y reactivar un comprador.
# Resultado esperado: se observa Suspendido y el estado final vuelve a Activo.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoAdministradorSuspendeYReactivaComprador_debeDejarloActivo(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    email_comprador, _password = CUENTAS["comprador"]
    _iniciar_sesion_admin(driver, wait)
    fila = _reactivar_si_esta_suspendido(driver, wait, email_comprador)
    estado_inicial = fila.text
    suspendido_observado = False
    estado_final = ""

    # ********* 2) LÓGICA DE LA PRUEBA *********
    try:
        fila.find_element(By.XPATH, ".//button[contains(.,'Suspender')]").click()
        motivo = wait.until(EC.visibility_of_element_located((By.ID, "motivo")))
        motivo.send_keys("Suspensión controlada para prueba ATDD de Laura")
        driver.find_element(By.XPATH, "//button[normalize-space()='Suspender']").click()

        fila_suspendida = wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//tr[.//td[contains(normalize-space(),'{email_comprador}')]]"
                    "[contains(.,'Suspendido')]",
                )
            )
        )
        suspendido_observado = "Suspendido" in fila_suspendida.text
        fila_suspendida.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
        wait.until(EC.alert_is_present()).accept()

        fila_activa = wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//tr[.//td[contains(normalize-space(),'{email_comprador}')]]"
                    "[contains(.,'Activo')]",
                )
            )
        )
        estado_final = fila_activa.text
    finally:
        # Protección para que una falla intermedia no deje suspendida la cuenta compartida.
        try:
            fila_actual = _abrir_compradores(driver, wait, email_comprador)
            if "Suspendido" in fila_actual.text:
                fila_actual.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
                wait.until(EC.alert_is_present()).accept()
                estado_final = wait.until(
                    EC.visibility_of_element_located(
                        (
                            By.XPATH,
                            f"//tr[.//td[contains(normalize-space(),'{email_comprador}')]]"
                            "[contains(.,'Activo')]",
                        )
                    )
                ).text
        except Exception:
            # El fallo original debe ser reportado por pytest; no se reemplazan asserts.
            pass

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "Activo" in estado_inicial
    assert suspendido_observado is True
    assert "Activo" in estado_final
