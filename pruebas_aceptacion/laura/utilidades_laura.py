"""
Utilidades compartidas por las 5 pruebas de aceptación de Laura (Integrante 4).
No es un archivo de pruebas: pytest no lo ejecuta.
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
