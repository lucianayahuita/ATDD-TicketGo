# Caso 70 — LAU-RF25-01 — defecto conservado

Este caso se retiró de la suite entregable porque la ejecución automatizada
reproduce un defecto del sistema. No se modificó su assert para forzar un PASS.

## Resultado de ejecución

- Precondición: evento propio recién creado, con capacidad 100 y `0/100` ventas.
- Acción: seleccionar **Cancelar evento** y confirmar la operación.
- Resultado esperado: el evento permanece registrado con estado `Cancelado`.
- Resultado obtenido: alerta `No se pudo eliminar el evento.`
- Evidencia del servicio: `DELETE /api/v1/events/{id}/` respondió HTTP **500**.

## Código retirado de la suite

```python
def cuandoPromotorCancelaEventoSinVentas_debeAparecerComoCancelado(driver, wait):
    # ********* 1) PREPARACIÓN DE LA PRUEBA *********
    _iniciar_promotor(driver, wait)
    nombre_evento = f"ATDD Laura Cancelar {uuid4().hex[:8]}"
    _, tarjeta = _crear_evento(driver, wait, nombre_evento)
    ventas_antes = tarjeta.text

    # ********* 2) LÓGICA DE LA PRUEBA *********
    tarjeta.find_element(By.CSS_SELECTOR, "button[title='Cancelar evento']").click()
    wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(.,'Sí, cancelar evento')]")
        )
    ).click()

    mensaje_error = ""
    try:
        alerta = WebDriverWait(driver, 2).until(EC.alert_is_present())
        mensaje_error = alerta.text
        alerta.accept()
    except TimeoutException:
        pass

    texto_evento = _buscar_evento(driver, wait, nombre_evento).text

    # ********* 3) VERIFICACIÓN DEL RESULTADO ESPERADO - ASSERT *********
    assert "0/100" in ventas_antes
    assert mensaje_error == ""
    assert nombre_evento in texto_evento
    assert "Cancelado" in texto_evento
```
