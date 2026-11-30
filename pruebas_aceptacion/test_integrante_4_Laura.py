"""
INTEGRANTE 4 — Laura Yackelin Pérez Estrada: pruebas de aceptación (ATDD)

FLUJO / PROCESO PROBADO:
  Gestión de eventos, tipos de entrada y administración de compradores.

Casos de origen: 62, 63, 64, 68 y 75
(LAU-RF22-02, LAU-RF22-03, LAU-RF22-04, LAU-RF24-01 y LAU-RF30-01).

Las pruebas usan Selenium, Chrome y datos registrados realmente en TicketGo.
"""

from datetime import date, timedelta
from uuid import uuid4

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import BASE_URL, CUENTAS


def _iniciar_promotor(driver, wait, email=None, password=None):
    """Inicia sesión seleccionando el rol Promotor en la interfaz."""
    if email is None or password is None:
        email, password = CUENTAS["promotor"]
    driver.get(f"{BASE_URL}/login")
    wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, ".role-card.promotor"))
    ).click()
    campo_email = driver.find_element(By.NAME, "email")
    campo_email.clear()
    campo_email.send_keys(email)
    campo_password = driver.find_element(By.NAME, "password")
    campo_password.clear()
    campo_password.send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.url_contains("/dashboard"))


def _iniciar_admin(driver, wait):
    """Inicia sesión con la cuenta SuperAdmin configurada para pruebas."""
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


def _buscar_evento(driver, wait, nombre):
    """Busca un evento del promotor por su nombre único."""
    driver.get(f"{BASE_URL}/dashboard/mis-eventos")
    buscador = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Buscar por nombre o ubicación...']")
        )
    )
    buscador.send_keys(nombre)
    return wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//div[contains(@class,'evento-card')]"
                f"[.//h3[normalize-space()=\"{nombre}\"]]",
            )
        )
    )


def _crear_evento(driver, wait, nombre):
    """Registra un evento real con capacidad para 100 personas."""
    fecha = date.today() + timedelta(days=120)
    driver.get(f"{BASE_URL}/dashboard/crear-evento")

    wait.until(EC.visibility_of_element_located((By.NAME, "nombre"))).send_keys(nombre)
    driver.find_element(By.NAME, "descripcion").send_keys(
        "Evento controlado para las pruebas de aceptación de Laura."
    )
    campo_fecha = driver.find_element(By.NAME, "fecha")
    # Se asigna la fecha en formato AAAA-MM-DD con JavaScript para que no dependa de si el teclado esta en espanol o ingles
    driver.execute_script(
        "const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;"
        "setter.call(arguments[0], arguments[1]);"
        "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));"
        "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));",
        campo_fecha, fecha.isoformat(),
    )
    wait.until(lambda pagina: campo_fecha.get_attribute("value") == fecha.isoformat())
    driver.find_element(By.NAME, "hora").send_keys("19:30")

    categorias = Select(driver.find_element(By.NAME, "categoria"))
    wait.until(lambda pagina: len(categorias.options) > 1)
    categorias.select_by_index(1)

    driver.find_element(By.NAME, "ubicacion").send_keys("Auditorio ATDD Laura")
    driver.find_element(By.NAME, "direccion").send_keys("Avenida Pruebas 123")
    driver.find_element(By.NAME, "ciudad").send_keys("La Paz")
    driver.find_element(By.NAME, "capacidad").send_keys("100")
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    alerta = wait.until(EC.alert_is_present())
    mensaje = alerta.text
    alerta.accept()
    wait.until(EC.url_contains("/dashboard/mis-eventos"))
    return mensaje, _buscar_evento(driver, wait, nombre)


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 1
#   Caso 62 — LAU-RF22-02 — RF-22: Rechazar evento con campos vacíos.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorIntentaCrearEventoVacio_debeMostrarValidacionesYNoCrearEvento(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    driver.get(f"{BASE_URL}/dashboard/crear-evento")
    wait.until(EC.visibility_of_element_located((By.NAME, "nombre")))

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()
    mensajes = wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".error-mensaje"))
    )
    errores = [mensaje.text for mensaje in mensajes if mensaje.text]
    url_actual = driver.current_url

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert url_actual.endswith("/dashboard/crear-evento")
    assert len(errores) >= 9
    assert any("nombre" in error.lower() for error in errores)
    assert any("descripción" in error.lower() for error in errores)
    assert any("capacidad" in error.lower() for error in errores)


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 2
#   Caso 63 — LAU-RF22-03 — RF-22: Crear y editar un evento propio.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorEditaEventoPropio_debePersistirNombreYUbicacion(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_original = f"ATDD Laura Editar {uuid4().hex[:8]}"
    nombre_nuevo = f"{nombre_original} Actualizado"
    ubicacion_nueva = "Teatro Municipal ATDD Sala B"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_original)

    tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").click()
    wait.until(
        lambda pagina: pagina.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_original
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    campo_nombre = driver.find_element(By.NAME, "nombre")
    campo_nombre.clear()
    campo_nombre.send_keys(nombre_nuevo)

    campo_ubicacion = driver.find_element(By.NAME, "ubicacion")
    campo_ubicacion.clear()
    campo_ubicacion.send_keys(ubicacion_nueva)
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    alerta = wait.until(EC.alert_is_present())
    mensaje_edicion = alerta.text
    alerta.accept()
    texto_evento = _buscar_evento(driver, wait, nombre_nuevo).text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert "actualizado exitosamente" in mensaje_edicion.lower()
    assert nombre_nuevo in texto_evento
    assert ubicacion_nueva in texto_evento


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 3
#   Caso 68 — LAU-RF24-01 — RF-24: Crear zona con 2 filas y 5 asientos.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorCreaTipoEntradaValido_debeMostrarZonaYCupoConfigurado(
    driver, wait
):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_evento = f"ATDD Laura Entradas {uuid4().hex[:8]}"
    nombre_zona = f"Balcon ATDD {uuid4().hex[:8]}"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_evento)

    tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").click()
    wait.until(
        lambda pagina: pagina.find_element(By.NAME, "nombre").get_attribute("value")
        == nombre_evento
    )

    # ********* 2) LÓGICA DE LA PRUEBA *********
    driver.find_element(By.XPATH, "//button[contains(.,'Zonas y entradas')]").click()
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Agregar Zona')]"))
    ).click()

    formulario = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".modal-formulario form"))
    )
    formulario.find_element(By.NAME, "nombre").send_keys(nombre_zona)
    Select(formulario.find_element(By.NAME, "tipoZona")).select_by_value("general")
    formulario.find_element(By.NAME, "descripcion").send_keys("Tipo adicional RF-24")
    formulario.find_element(By.NAME, "precio").send_keys("70")
    formulario.find_element(By.NAME, "filas").send_keys("2")
    formulario.find_element(By.NAME, "asientosPorFila").send_keys("5")
    formulario.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    zona = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//*[.//h4[normalize-space()=\"{nombre_zona}\"]]")
        )
    )
    texto_zona = zona.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert nombre_zona in texto_zona
    assert "2 filas" in texto_zona
    assert "5 asientos/fila" in texto_zona
    assert "10 asientos" in texto_zona


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 4
#   Caso 64 — LAU-RF22-04 — RF-22: Impedir editar un evento ajeno.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoPromotorIntentaEditarEventoAjeno_debeRecibirAccesoDenegado(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_evento = f"ATDD Laura Propietario {uuid4().hex[:8]}"
    mensaje_creacion, tarjeta = _crear_evento(driver, wait, nombre_evento)
    url_edicion = tarjeta.find_element(By.CSS_SELECTOR, "a[title='Editar']").get_attribute(
        "href"
    )
    driver.get(f"{BASE_URL}/dashboard")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-logout"))).click()
    wait.until(EC.url_contains("/login"))

    email_ajeno = f"laura.atdd.promotorb.{uuid4().hex[:8]}@example.test"
    password_ajeno = "LauraATDD1234!"
    _iniciar_admin(driver, wait)
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Promotores')]") )
    ).click()
    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Crear Promotor')]") )
    ).click()

    modal = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".create-user-modal"))
    )
    modal.find_element(By.CSS_SELECTOR, "input[type='email']").send_keys(email_ajeno)
    passwords = modal.find_elements(By.CSS_SELECTOR, "input[type='password']")
    passwords[0].send_keys(password_ajeno)
    passwords[1].send_keys(password_ajeno)
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Nombre']").send_keys("Laura")
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Apellido']").send_keys(
        "Promotor B"
    )
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Nombre de la empresa']").send_keys(
        "Empresa ATDD Laura"
    )
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='NIT']").send_keys("123456789")
    modal.find_element(By.CSS_SELECTOR, "input[placeholder='Número de cuenta']").send_keys(
        "100200300"
    )
    modal.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    cuenta_creada = wait.until(
        EC.invisibility_of_element_located((By.CSS_SELECTOR, ".create-user-modal"))
    )
    driver.find_element(By.CSS_SELECTOR, ".logout-btn").click()
    wait.until(EC.url_contains("/login"))

    # ********* 2) LÓGICA DE LA PRUEBA *********
    _iniciar_promotor(driver, wait, email_ajeno, password_ajeno)
    driver.get(url_edicion)
    campo_nombre = wait.until(EC.visibility_of_element_located((By.NAME, "nombre")))
    wait.until(lambda pagina: campo_nombre.get_attribute("value") == nombre_evento)
    campo_nombre.clear()
    campo_nombre.send_keys("ALTERACION NO AUTORIZADA")
    driver.find_element(By.CSS_SELECTOR, "button.btn-guardar").click()

    alerta = wait.until(EC.alert_is_present())
    mensaje_rechazo = alerta.text
    alerta.accept()
    driver.get(f"{BASE_URL}/dashboard")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn-logout"))).click()
    wait.until(EC.url_contains("/login"))

    _iniciar_promotor(driver, wait)
    texto_persistido = _buscar_evento(driver, wait, nombre_evento).text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "creado exitosamente" in mensaje_creacion.lower()
    assert cuenta_creada is True
    assert "no tienes permisos" in mensaje_rechazo.lower()
    assert "solo el promotor" in mensaje_rechazo.lower()
    assert nombre_evento in texto_persistido
    assert "ALTERACION NO AUTORIZADA" not in texto_persistido


# ══════════════════════════════════════════════════════════════════════════════
# PRUEBA DE ACEPTACIÓN 5
#   Caso 75 — LAU-RF30-01 — RF-30: Suspender y reactivar un comprador.
# ══════════════════════════════════════════════════════════════════════════════
def cuandoAdministradorSuspendeYReactivaComprador_debeDejarloActivo(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    email_comprador, _ = CUENTAS["comprador"]
    _iniciar_admin(driver, wait)

    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(.,'Compradores')]"))
    ).click()
    buscador = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, "input[placeholder='Buscar por email o nombre...']")
        )
    )
    buscador.send_keys(email_comprador)
    fila = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, f"//tr[.//td[contains(.,'{email_comprador}')]]")
        )
    )

    if "Suspendido" in fila.text:
        fila.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
        wait.until(EC.alert_is_present()).accept()
        fila = wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Activo')]",
                )
            )
        )
    estado_inicial = fila.text

    # ********* 2) LÓGICA DE LA PRUEBA *********
    fila.find_element(By.XPATH, ".//button[contains(.,'Suspender')]").click()
    wait.until(EC.visibility_of_element_located((By.ID, "motivo"))).send_keys(
        "Suspensión controlada para prueba ATDD de Laura"
    )
    driver.find_element(By.XPATH, "//button[normalize-space()='Suspender']").click()

    fila_suspendida = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Suspendido')]",
            )
        )
    )
    estado_suspendido = fila_suspendida.text
    fila_suspendida.find_element(By.XPATH, ".//button[contains(.,'Reactivar')]").click()
    wait.until(EC.alert_is_present()).accept()
    fila_activa = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//tr[.//td[contains(.,'{email_comprador}')]][contains(.,'Activo')]",
            )
        )
    )
    estado_final = fila_activa.text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "Activo" in estado_inicial
    assert "Suspendido" in estado_suspendido
    assert "Activo" in estado_final
