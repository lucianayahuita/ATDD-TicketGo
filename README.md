# ATDD-TicketGo

Pruebas de aceptación (**ATDD – Acceptance Test-Driven Development**) del sistema **TicketGo**,
plataforma de venta de entradas. Las pruebas abren Chrome y recorren la aplicación como lo haría
un usuario real.

> El código de la aplicación vive en otro repositorio (ProyectoGestionCalidad). Este repositorio
> contiene **solo las pruebas**, igual que el repositorio de ejemplo del docente (`gpalabral/ATDD`).

---

## 🧰 Herramientas

| Herramienta | Uso |
|---|---|
| **Python 3.10+** | Lenguaje de las pruebas |
| **Selenium WebDriver 4** | Controla el navegador Chrome (clics, escribir, leer la página) |
| **pytest** | Ejecuta las pruebas y verifica con `assert` |
| **Google Chrome** | Navegador donde se ejecutan las pruebas (ChromeDriver se configura solo) |

Equivalencia con el ejemplo del docente (Java): `TestNG` → `pytest`, `@BeforeTest`/`@AfterTest` →
fixture `driver` en `conftest.py`, `Assert.assertEquals` → `assert`.

---

## 📁 Estructura

```
ATDD-TicketGo/
├── README.md
├── requirements.txt              # selenium + pytest
├── pytest.ini                    # configuración de pytest (funciones "cuando...")
└── pruebas_aceptacion/
    ├── conftest.py               # abre/cierra Chrome, URL base, cuentas de prueba, login
    ├── test_00_ejemplo_login.py  # ejemplo de referencia del formato
    ├── test_integrante_1_Ariana.py
    ├── test_integrante_2_Marcia.py
    ├── test_integrante_3_Luciana.py
    ├── test_integrante_4_Integrante4.py
    └── test_integrante_5_Integrante5.py
```

Cada integrante tiene **su propio archivo con 5 pruebas** (5 integrantes × 5 = **25 pruebas**).
Renombren su archivo con su nombre si todavía dice `IntegranteN`.

---

## 🚀 Cómo levantar y ejecutar las pruebas

### 1. Levantar la aplicación TicketGo (en el repositorio del proyecto)

Las pruebas de aceptación necesitan la aplicación **encendida**:

```bash
cd ProyectoGestionCalidad
docker compose up -d
```

Si es la primera vez (o se borraron los volúmenes), cargar los datos iniciales:

```bash
docker compose exec service-auth python seed_superadmin_role.py
docker compose exec service-auth python seed_users.py
docker compose exec service-events python seed_categories.py
```

Verificar que http://localhost:3000 abre en el navegador.

### 2. Preparar este repositorio (solo la primera vez)

```bash
cd ATDD-TicketGo
python -m venv venv
```

Activar el entorno:

| Terminal | Comando |
|---|---|
| Git Bash | `source venv/Scripts/activate` |
| PowerShell | `venv\Scripts\Activate.ps1` |
| Linux / macOS | `source venv/bin/activate` |

```bash
pip install -r requirements.txt
```

### 3. Ejecutar las pruebas

```bash
pytest                                                        # todas
pytest pruebas_aceptacion/test_integrante_3_Luciana.py        # solo un integrante
pytest -k ComprarSinEntradas                                  # una prueba por parte de su nombre
```

Chrome se abrirá solo y realizará los pasos. Para ejecutar sin ventana:

| Terminal | Comando |
|---|---|
| Git Bash | `HEADLESS=1 pytest` |
| PowerShell | `$env:HEADLESS="1"; pytest` |

Si el frontend corre en otra URL: `BASE_URL=http://localhost:3001 pytest`.

Las pruebas que aún no se implementaron aparecen como **SKIPPED** (pendientes), no como aprobadas.

---

## ✍️ Formato de cada prueba de aceptación

Cada archivo indica el **flujo** probado y la **historia de usuario**. Cada prueba indica el **caso de
prueba del Entregable #2** al que corresponde, sus pasos y el resultado esperado, y tiene las 3 partes:

```python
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
```

- **Nombres:** `cuando<Condición>_debe<ResultadoEsperado>` (si no empiezan con `cuando`, pytest no las ejecuta).
- **Esperas:** usar `wait.until(...)` en lugar de `time.sleep(...)`.
- **Login rápido:** agregar `iniciar_sesion` como parámetro y llamar `iniciar_sesion("comprador")`
  (roles: `superadmin`, `admin`, `promotor`, `comprador`).

---

## 🗂️ Flujos y casos de prueba por integrante

| Integrante | Flujo / proceso | Archivo | Pruebas |
|---|---|---|:---:|
| Ariana | _por definir_ | `test_integrante_1_Ariana.py` | 5 |
| Marcia | Exploración de eventos, historial de compras y selección de asientos (Comprador) | `test_integrante_2_Marcia.py` | 5 |
| Luciana Cecilia Yahuita Lazarte | Inicio/cierre de sesión y registro de usuarios | `test_integrante_3_Luciana.py` | 5 |
| Integrante 4 | _por definir_ | `test_integrante_4_Integrante4.py` | 5 |
| Integrante 5 | _por definir_ | `test_integrante_5_Integrante5.py` | 5 |
| **Total** | | | **25** |

Los 5 casos de cada integrante deben ser parte de los casos de prueba del **Entregable #2**.

### Integrante 2 — Marcia

**Flujo / proceso:** exploración del catálogo de eventos, historial de compras y límite de selección de asientos (rol Comprador).
**Archivo:** `pruebas_aceptacion/test_integrante_2_Marcia.py`

Estas pruebas usan el **sistema real** (sin datos simulados): inician sesión con una cuenta real de Comprador y leen eventos y compras de la base de datos de TicketGo.

| # | Prueba de aceptación | Caso de prueba (Entregable #2) | Qué verifica |
|---|---|---|---|
| 1 | `cuandoCompradorConsultaEventosDisponibles_debeVerSuInformacion` | Caso 31 — Visualizar eventos disponibles | En "Explorar Eventos", al abrir un evento se muestra su detalle con el mismo nombre; si no hay eventos, se muestra el mensaje de catálogo vacío |
| 2 | `cuandoCompradorConsultaElCatalogo_debeMostrarLosEventosRealesDisponibles` | Caso 32 — Catálogo de eventos | Cada tarjeta del catálogo tiene título y enlace al detalle; si no hay eventos, se muestra el mensaje de catálogo vacío |
| 3 | `cuandoCompradorTieneCompras_debeConsultarSuHistorialYDetalles` | Caso 33 — Consultar historial de compras | En "Mis Compras", el detalle de una compra coincide con la compra seleccionada (evento, importe, tipo y total pagado) y al cerrarlo se vuelve al listado |
| 4 | `cuandoCompradorAbreSuHistorial_debeMostrarElEstadoRealDeSusCompras` | Caso 34 — Historial de compras | El historial muestra las compras del comprador o, si no tiene, el mensaje de historial vacío (nunca ambos a la vez) |
| 5 | `cuandoCompradorConsultaUnEvento_debeRespetarLaDisponibilidadRealDeEntradas` | Caso 35 — Límite de cinco asientos | Al intentar seleccionar 6 asientos en "El lago de los cisnes 2" se muestra "Puedes seleccionar máximo 5 asientos a la vez." |

**Prerrequisitos (datos que deben existir en TicketGo antes de ejecutar):**

1. TicketGo encendido (`docker compose up -d`) y accesible en http://localhost:3000.
2. Una **cuenta real con rol Comprador** que pueda iniciar sesión. Si no existe, crearla registrándose en `/registro` o con `seed_users.py` (crea `comprador@ticketproject.com` / `Comprador1234!`).
3. Para la **prueba 3**: ese comprador debe tener **al menos una compra** (en cualquier evento **distinto** de "El lago de los cisnes 2").
4. Para la **prueba 5**:
   - Debe existir un evento **publicado** llamado **"El lago de los cisnes 2"**, con un tipo de entrada con mapa de asientos y **al menos 6 asientos disponibles**.
   - El comprador **no** debe tener una compra activa o pendiente de ese evento. Si la tiene, la página muestra "Ya compraste entrada" en lugar de "Seleccionar Asientos" y la prueba falla.

**Ejecutar** (Git Bash, desde `ATDD-TicketGo` con el `venv` activo). Las credenciales del comprador se pasan por variables de entorno para no escribirlas en el código:

```bash
export REAL_BUYER_EMAIL="correo-del-comprador@ejemplo.com"
export REAL_BUYER_PASSWORD='ContraseñaDelComprador'
pytest pruebas_aceptacion/test_integrante_2_Marcia.py -s
```

En PowerShell:

```powershell
$env:REAL_BUYER_EMAIL="correo-del-comprador@ejemplo.com"; $env:REAL_BUYER_PASSWORD="ContraseñaDelComprador"; pytest pruebas_aceptacion/test_integrante_2_Marcia.py -s
```

Resultado esperado: `5 passed`.

> Las variables de entorno solo duran mientras la terminal esté abierta. Si no se configuran, las pruebas se detienen con el mensaje "Configura REAL_BUYER_EMAIL y REAL_BUYER_PASSWORD".

### Integrante 3 — Luciana Cecilia Yahuita Lazarte

**Flujo / proceso:** inicio y cierre de sesión (Promotor y Administrador) y registro de usuarios.
**Requisitos:** RF-01, RF-05, RF-29 · **Archivo:** `pruebas_aceptacion/test_integrante_3_Luciana.py`

| # | Prueba de aceptación | Caso de prueba (Entregable #2) | Qué verifica |
|---|---|---|---|
| 1 | `cuandoPromotorIngresaCredencialesValidas_debeIngresarASuDashboard` | CP1 (RF-01) | Un Promotor con correo y contraseña válidos inicia sesión y es redirigido a su dashboard |
| 2 | `cuandoContrasenaEsIncorrecta_debeMostrarErrorYNoIngresar` | CP14 (RF-01) | Con una contraseña incorrecta se muestra "Correo o contraseña incorrectos." y no se ingresa al dashboard |
| 3 | `cuandoUsuarioCierraSesionYVuelveAIngresar_debeEntrarNuevamenteAlDashboard` | CP13 (RF-01) | Al presionar "Salir" se vuelve a /login y, al iniciar sesión otra vez con las mismas credenciales, se ingresa al dashboard |
| 4 | `cuandoAdministradorIngresaCredencialesAsignadas_debeIngresarAlPanelAdmin` | CP15 (RF-29) | El Administrador inicia sesión en /admin/login y es redirigido al panel de administración |
| 5 | `cuandoConfirmacionDeContrasenaNoCoincide_noDebePermitirElRegistro` | CP12 (RF-05) | En el registro, si la confirmación de contraseña no coincide se muestra "Las contraseñas no coinciden" y el usuario no se registra |

Ejecutar:

```bash
pytest pruebas_aceptacion/test_integrante_3_Luciana.py -s
```

Resultado esperado: `5 passed`.
