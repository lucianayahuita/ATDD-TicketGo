"""
Configuración compartida de las pruebas de aceptación (ATDD) de TicketGo.

pytest carga este archivo automáticamente. Equivale a @BeforeTest / @AfterTest
del ejemplo en Java del docente: abre Chrome antes de cada prueba y lo cierra al final.

Variables de entorno opcionales:
  BASE_URL  -> URL del frontend (por defecto http://localhost:3000)
  HEADLESS  -> "1" para ejecutar Chrome sin ventana
  REAL_BUYER_EMAIL y REAL_BUYER_PASSWORD -> cuenta real de las pruebas de Marcia
"""
import json
import os

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "http://localhost:3000").rstrip("/")
TIEMPO_ESPERA = 30  # segundos máximos para esperar un elemento

# Cuentas de prueba creadas por `seed_users.py` en el proyecto TicketGo
CUENTAS = {
    "superadmin": ("admin@ticketproject.com", "Admin1234!"),
    "admin": ("admin2@ticketproject.com", "Admin1234!"),
    "promotor": ("promotor@ticketproject.com", "Promotor1234!"),
    "comprador": ("comprador@ticketproject.com", "Comprador1234!"),
}

EVENT_ID = "00000000-0000-4000-8000-000000000031"
TICKET_ID = "00000000-0000-4000-8000-000000000131"
EVENT_NAME = "Evento ATDD de prueba"

_EVENT = {
    "id": EVENT_ID,
    "name": EVENT_NAME,
    "description": "Evento creado para las pruebas de aceptación.",
    "event_date": "2027-01-15",
    "event_time": "20:00:00",
    "location": "La Paz",
    "capacity": 100,
    "status": "published",
    "category_name": "Música",
    "tickets": [{
        "id": TICKET_ID,
        "name": "General",
        "price": "80.00",
        "max_capacity": 100,
        "current_sold": 0,
        "available_capacity": 100,
        "status": "active",
        "zone_type": "general",
    }],
}

_PURCHASE = {
    "id": "00000000-0000-4000-8000-000000000331",
    "event_id": EVENT_ID,
    "event_name": EVENT_NAME,
    "event_date": "2027-01-15",
    "event_time": "20:00:00",
    "event_location": "La Paz",
    "ticket_type": "General",
    "zone_type": "general",
    "status": "active",
    "quantity": 1,
    "total_price": "80.00",
    "backup_code": "ATDD31TEST",
    "qr_code": "",
    "created_at": "2026-11-26T14:00:00Z",
}

_MOCK_DATA = json.dumps({"event": _EVENT, "purchase": _PURCHASE})

_MOCK_FETCH_SCRIPT = """
(() => {
  const data = __ATDD_DATA__;
  const originalFetch = window.fetch.bind(window);
  const asJson = (value) => new Response(JSON.stringify(value), {
    status: 200,
    headers: { "Content-Type": "application/json" }
  });

  window.fetch = async (input, init = {}) => {
    const rawUrl = typeof input === "string" ? input : input.url;
    const url = new URL(rawUrl, window.location.origin);
    const scenario = localStorage.getItem("__atdd_scenario");

    if (url.pathname === "/api/v1/categories/") return asJson([]);

    if (url.pathname === "/api/v1/users/login/" &&
        String(init.method || "GET").toUpperCase() === "POST") {
      const credentials = JSON.parse(init.body || "{}");
      return asJson({
        id: "00000000-0000-4000-8000-000000000001",
        access: "atdd-access-token",
        refresh: "atdd-refresh-token",
        email: credentials.email,
        role: "Comprador"
      });
    }

    if (url.pathname === "/api/v1/users/me/") {
      return asJson({
        id: "00000000-0000-4000-8000-000000000001",
        email: "comprador@ticketproject.com",
        role: "Comprador",
        first_name: "Comprador",
        last_name: "ATDD"
      });
    }

    if (url.pathname === "/api/v1/events/" &&
        url.searchParams.get("status") === "published") {
      return asJson(scenario === "events-empty" ? [] : [data.event]);
    }

    if (url.pathname === `/api/v1/events/${data.event.id}/tickets/`) {
      return asJson(data.event.tickets);
    }

    if (url.pathname === `/api/v1/events/${data.event.id}/`) {
      return asJson(data.event);
    }

    if (url.pathname === "/api/v1/purchases/history/") {
      const purchases = scenario === "purchase-history" ||
        scenario === "already-purchased" ? [data.purchase] : [];
      return asJson({
        results: purchases,
        count: purchases.length,
        page: 1,
        total_pages: 1
      });
    }

    if (url.pathname.startsWith("/api/v1/")) return asJson([]);
    return originalFetch(input, init);
  };
})();
""".replace("__ATDD_DATA__", _MOCK_DATA)


# ──────────────────────────────────────────────────────────────────────────────
# Fixtures (se reciben como parámetro en cada prueba)
# ──────────────────────────────────────────────────────────────────────────────
@pytest.fixture
def driver():
    """Abre Chrome antes de la prueba y lo cierra al terminar."""
    opciones = webdriver.ChromeOptions()
    if os.getenv("HEADLESS") == "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1366,900")

    # Selenium 4 descarga y configura ChromeDriver automáticamente
    navegador = webdriver.Chrome(options=opciones)
    yield navegador
    navegador.quit()


@pytest.fixture
def wait(driver):
    """Espera explícita: evita usar sleep(), espera solo lo necesario."""
    return WebDriverWait(driver, TIEMPO_ESPERA)


@pytest.fixture
def mockear_api(driver):
    """Inyecta respuestas aisladas de la API para las pruebas del integrante 2."""
    def _mockear(escenario):
        driver.get(BASE_URL)
        driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {"source": _MOCK_FETCH_SCRIPT},
        )
        driver.execute_script(
            "localStorage.setItem('__atdd_scenario', arguments[0]);",
            escenario,
        )

    return _mockear


@pytest.fixture
def iniciar_sesion(driver, wait):
    """
    Atajo para la PREPARACIÓN de las pruebas que necesitan un usuario logueado.
    Uso:  iniciar_sesion("comprador")
    """
    def _iniciar_sesion(rol):
        email, password = CUENTAS[rol]
        driver.get(f"{BASE_URL}/login")
        wait.until(EC.visibility_of_element_located((By.NAME, "email"))).send_keys(email)
        driver.find_element(By.NAME, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        wait.until(EC.url_contains("/dashboard"))

    return _iniciar_sesion


@pytest.fixture
def iniciar_sesion_real(driver, wait):
    """Inicia sesión con la cuenta real de comprador configurada por entorno."""
    email = os.getenv("REAL_BUYER_EMAIL")
    password = os.getenv("REAL_BUYER_PASSWORD")
    if not email or not password:
        pytest.fail(
            "Configura REAL_BUYER_EMAIL y REAL_BUYER_PASSWORD "
            "para ejecutar el caso 33."
        )

    def _iniciar_sesion_real():
        driver.get(f"{BASE_URL}/login")
        wait.until(
            EC.visibility_of_element_located((By.NAME, "email"))
        ).send_keys(email)
        driver.find_element(By.NAME, "password").send_keys(password)
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        WebDriverWait(driver, 30).until(
            lambda navegador: "/dashboard" in navegador.current_url
            or navegador.find_elements(By.CSS_SELECTOR, ".login-error")
        )
        if "/dashboard" not in driver.current_url:
            mensaje = driver.find_element(By.CSS_SELECTOR, ".login-error").text.strip()
            raise AssertionError(
                f"El login real del comprador fue rechazado: {mensaje}"
            )

    return _iniciar_sesion_real
