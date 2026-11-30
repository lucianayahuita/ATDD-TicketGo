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
    ├── test_integrante_4_Laura.py
    └── test_integrante_5_Carlos.py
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

Las 25 pruebas de los 5 integrantes están implementadas (más el ejemplo `test_00`).

---

## ✅ Guía paso a paso: ejecutar TODAS las pruebas y generar el reporte

Seguir estos pasos en orden evita los errores más comunes. Usar **Git Bash**.

### Paso 1 — Encender TicketGo

En el repositorio del proyecto (`ProyectoGestionCalidad`):

```bash
docker compose up -d
```

Abrir http://localhost:3000 en el navegador y verificar que cargue la página de inicio.

> **Si aparece "404 This page could not be found"** (la caché de Next.js quedó desactualizada):
>
> ```bash
> docker exec frontend rm -rf .next; docker restart frontend
> ```
>
> Esperar ~30 segundos y volver a abrir la página.

> **No usar `--build`** salvo que hayan cambiado los `Dockerfile` o `requirements.txt` del proyecto: necesita Internet para descargar imágenes y, sin conexión, falla con `no such host`.

### Paso 2 — Datos necesarios (solo la primera vez)

Crear las cuentas de prueba (no duplica las que ya existen):

```bash
docker compose exec service-auth python seed_users.py
```

Además deben existir en TicketGo (ver los prerrequisitos de cada integrante más abajo):

- Eventos publicados con **"La Paz"** en la Ubicación, de categoría **Música** y **Arte**, y con precios distintos (pruebas de Ariana).
- El evento publicado **"El lago de los cisnes 2"** con mapa de asientos (≥ 6 libres) y un comprador real con al menos una compra en **otro** evento (pruebas de Marcia).

### Paso 3 — Desactivar los eventos de prueba acumulados (antes de CADA ejecución completa)

Las pruebas de Laura y Carlos crean eventos `ATDD ...` en cada ejecución. El catálogo solo muestra los primeros **50** eventos publicados, así que si se acumulan, otros eventos (como "El lago de los cisnes 2") dejan de aparecer y fallan las pruebas que los buscan. Este comando **no borra** nada, solo los marca como cancelados:

```bash
docker exec events_db psql -U admin -d events_db -c "UPDATE events_event SET status='cancelled' WHERE status='published' AND name LIKE 'ATDD%';"
```

### Paso 4 — Preparar este repositorio

```bash
cd ATDD-TicketGo
source venv/Scripts/activate        # si no existe: python -m venv venv
pip install -r requirements.txt     # selenium, pytest, requests, pytest-html
```

### Paso 5 — Configurar la cuenta de comprador (pruebas de Marcia)

En la **misma terminal** donde se ejecutará `pytest` (las variables se pierden al cerrarla):

```bash
export REAL_BUYER_EMAIL="correo-del-comprador@ejemplo.com"
export REAL_BUYER_PASSWORD='ContraseñaDelComprador'
```

### Paso 6 — Ejecutar todas las pruebas y generar el reporte

```bash
pytest -v --html=reportes/reporte_aceptacion.html --self-contained-html
```

Tarda ~4–5 minutos. Resultado esperado: **`26 passed`** (25 de los integrantes + el ejemplo `test_00`).

### Paso 7 — Ver el reporte de ejecución

```bash
start reportes/reporte_aceptacion.html
```

El reporte HTML muestra la fecha y hora, el resumen (passed/failed) y cada prueba con su resultado y duración.

### Si algo falla

| Síntoma | Causa | Solución |
|---|---|---|
| `Configura REAL_BUYER_EMAIL y REAL_BUYER_PASSWORD` | Faltan las variables del Paso 5 | Repetir el Paso 5 en la misma terminal |
| `ModuleNotFoundError: No module named ...` | Faltan dependencias | `pip install -r requirements.txt` |
| `TimeoutException` en el login o al cargar una página | El frontend responde 404 o está lento (modo desarrollo) | Revisar http://localhost:3000; si da 404, limpiar la caché (Paso 1) y volver a ejecutar |
| `No se encontró El lago de los cisnes 2` | Demasiados eventos `ATDD` publicados | Repetir el Paso 3 |
| `ERR_CONNECTION_REFUSED` | TicketGo está apagado | Repetir el Paso 1 |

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
| Ariana | Búsqueda, ordenamiento y filtrado de eventos (Comprador) | `test_integrante_1_Ariana.py` | 5 |
| Marcia | Exploración de eventos, historial de compras y selección de asientos (Comprador) | `test_integrante_2_Marcia.py` | 5 |
| Luciana Cecilia Yahuita Lazarte | Inicio/cierre de sesión y registro de usuarios | `test_integrante_3_Luciana.py` | 5 |
| Laura | Gestión de eventos y zonas (Promotor) y suspensión de usuarios (Administrador) | `test_integrante_4_Laura.py` | 5 |
| Carlos | Cola virtual y concurrencia (Comprador) | `test_integrante_5_Carlos.py` | 5 |
| **Total** | | | **25** |

Los 5 casos de cada integrante deben ser parte de los casos de prueba del **Entregable #2**.

### Integrante 1 — Ariana

**Flujo / proceso:** búsqueda, ordenamiento y filtrado de eventos (rol Comprador).
**Archivo:** `pruebas_aceptacion/test_integrante_1_Ariana.py`

Usa **datos reales** (sin mocks): inicia sesión con `comprador@ticketproject.com` y trabaja sobre los eventos publicados.

| # | Prueba de aceptación | Caso de prueba (Entregable #2) | Qué verifica |
|---|---|---|---|
| 1 | `cuandoCompradorBuscaPorNombreDebeMostrarEventosCoincidentes` | Caso 16 — Buscar eventos por nombre | Solo se muestran los eventos cuyo nombre contiene el texto buscado |
| 2 | `cuandoCompradorBuscaPorCiudadDebeMostrarEventosCoincidentes` | Caso 17 — Buscar eventos por ciudad | Al buscar "La Paz" solo se muestran eventos de esa ciudad |
| 3 | `cuandoCompradorOrdenaPorPrecioDebeVerAmbosOrdenes` | Caso 19 — Ordenar por precio | Los eventos se ordenan de menor a mayor y de mayor a menor precio |
| 4 | `cuandoCompradorFiltraPorCategoriaMusicaDebeVerSoloEventosDeMusica` | Caso 23 — Filtrar por "Música" | Solo se muestran eventos de la categoría "Música" |
| 5 | `cuandoCompradorFiltraPorCategoriaArteDebeVerSoloEventosDeArte` | Caso 24 — Filtrar por "Arte" | Solo se muestran eventos de la categoría "Arte" |

**Prerrequisitos:**

1. Cuentas creadas con `seed_users.py` (en particular `comprador@ticketproject.com`).
2. Eventos **publicados**: al menos uno cuya **Ubicación** contenga "La Paz" (TicketGo no guarda el campo Ciudad y muestra la ubicación en su lugar), al menos uno de **Música**, uno de **Arte** y dos con **precios distintos**.

Ejecutar:

```bash
pytest pruebas_aceptacion/test_integrante_1_Ariana.py -s
```

Resultado esperado: `5 passed`.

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

### Integrante 4 — Laura

**Flujo / proceso:** gestión de eventos y zonas por el Promotor y suspensión de usuarios por el Administrador.
**Requisitos:** RF-22, RF-24, RF-30 · **Archivo:** `pruebas_aceptacion/test_integrante_4_Laura.py`

Usa **datos reales** (sin mocks). Las pruebas 2, 3 y 4 **crean eventos nuevos** en la base de datos en cada ejecución.

| # | Prueba de aceptación | Caso de prueba (Entregable #2) | Qué verifica |
|---|---|---|---|
| 1 | `cuandoPromotorIntentaCrearEventoVacio_debeMostrarValidacionesYNoCrearEvento` | Caso 62 — LAU-RF22-02 (RF-22) | Al intentar crear un evento con campos vacíos se muestran las validaciones y no se crea el evento |
| 2 | `cuandoPromotorEditaEventoPropio_debePersistirNombreYUbicacion` | Caso 63 — LAU-RF22-03 (RF-22) | El promotor crea y edita su propio evento, y el nombre y la ubicación nuevos se guardan |
| 3 | `cuandoPromotorCreaTipoEntradaValido_debeMostrarZonaYCupoConfigurado` | Caso 68 — LAU-RF24-01 (RF-24) | Se crea una zona de 2 filas × 5 asientos y se muestra con su cupo configurado |
| 4 | `cuandoPromotorIntentaEditarEventoAjeno_debeRecibirAccesoDenegado` | Caso 64 — LAU-RF22-04 (RF-22) | Un promotor no puede editar un evento de otro promotor (acceso denegado) |
| 5 | `cuandoAdministradorSuspendeYReactivaComprador_debeDejarloActivo` | Caso 75 — LAU-RF30-01 (RF-30) | El administrador suspende y luego reactiva a un comprador, que queda activo |

**Prerrequisitos:** cuentas creadas con `seed_users.py`: `promotor@ticketproject.com`, `admin@ticketproject.com` y `comprador@ticketproject.com`.

Ejecutar:

```bash
pytest pruebas_aceptacion/test_integrante_4_Laura.py -s
```

Resultado esperado: `5 passed`.

### Integrante 5 — Carlos

**Flujo / proceso:** cola virtual de compra y control de concurrencia (rol Comprador).
**Archivo:** `pruebas_aceptacion/test_integrante_5_Carlos.py`

Usa **datos reales**: la preparación crea por API un evento nuevo con cola de **1 usuario concurrente** y hace que un primer comprador ocupe ese cupo; la lógica y la verificación se hacen con Selenium sobre el frontend real y consultando el estado de la cola en `service-queue`.

| # | Prueba de aceptación | Qué verifica |
|---|---|---|
| 1 | `cuandoElCupoConcurrenteEstaOcupado_elSegundoCompradorEntraEnCola` | Si el cupo concurrente está ocupado, un segundo comprador que presiona "Comprar" entra a la cola de espera en la posición #1 |
| 2 | `cuandoElCompradorConsultaSuPosicionYTiempoEstimado_debeVerDatosActualizados` | El comprador en cola ve su posición y el tiempo estimado de espera, coherentes con los datos del backend |
| 3 | `cuandoElCompradorAbandonaLaCola_debeLiberarSuPosicion` | Al presionar "Salir de la cola", desaparece la pantalla de espera y el backend registra el estado `left` |
| 4 | `cuandoSeLiberaUnCupo_elSiguienteCompradorEsAdmitido` | Cuando el primer comprador libera su cupo, el siguiente en la cola es admitido automáticamente (`admitted`) |
| 5 | `cuandoElCompradorMinimizaYRegresaALaCola_debeConservarSuPosicion` | Si el comprador sale de la pantalla y vuelve, conserva su posición en la cola |

**Prerrequisitos:**

1. Cuentas creadas con `seed_users.py`: `promotor@ticketproject.com` y `comprador@ticketproject.com`. El segundo comprador (`comprador.atdd.cola@ticketproject.com`) lo crea la prueba automáticamente si no existe.
2. `service-auth` (8000), `service-events` (8002) y `service-queue` (8003) encendidos, porque la preparación llama directamente a sus APIs.
3. Librería `requests` instalada (incluida en `requirements.txt`).
4. Cada ejecución crea eventos `ATDD Cola Virtual ...`; antes de una ejecución completa, desactivar los eventos `ATDD` acumulados (ver la guía paso a paso, Paso 3).

Ejecutar:

```bash
pytest pruebas_aceptacion/test_integrante_5_Carlos.py -s
```

Resultado esperado: `5 passed`.

---

## ▶️ Ejecutar todas las pruebas del equipo

Las pruebas de Marcia necesitan las variables `REAL_BUYER_EMAIL` y `REAL_BUYER_PASSWORD` (ver su sección). En Git Bash, desde `ATDD-TicketGo` con el `venv` activo:

```bash
export REAL_BUYER_EMAIL="correo-del-comprador@ejemplo.com"
export REAL_BUYER_PASSWORD='ContraseñaDelComprador'
pytest
```

| Integrante | Pruebas implementadas |
|---|:---:|
| 1 — Ariana | 5 |
| 2 — Marcia | 5 |
| 3 — Luciana | 5 |
| 4 — Laura | 5 |
| 5 — Carlos | 5 |
| **Total implementado** | **25 de 25** |

Con el ejemplo `test_00_ejemplo_login.py`, `pytest` ejecuta **26 pruebas**. Resultado esperado: `26 passed`.

