"""
EJEMPLO DE REFERENCIA (no cuenta como prueba de ningún integrante).
Muestra el formato que deben seguir todas las pruebas de aceptación.

HISTORIA DE USUARIO:
  Como comprador quiero iniciar sesión para poder comprar entradas.

PRUEBA DE ACEPTACIÓN:
  Verificar que un comprador con credenciales válidas ingresa al dashboard.
  Pasos:
    1. Abrir la página de login
    2. Ingresar email y contraseña válidos
    3. Presionar "Iniciar sesión"
  Resultado esperado: el sistema redirige a /dashboard
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, CUENTAS


def cuandoCompradorIngresaCredencialesValidas_debeEntrarAlDashboard(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    email, password = CUENTAS["comprador"]
    driver.get(f"{BASE_URL}/login")

    # ********* 2) LÓGICA DE LA PRUEBA *********
    wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(email)
    driver.find_element(By.NAME, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    wait.until(EC.url_contains("/dashboard"))
    assert "/dashboard" in driver.current_url
