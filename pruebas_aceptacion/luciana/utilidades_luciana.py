"""
Utilidades compartidas por las 5 pruebas de aceptación de Luciana Cecilia Yahuita Lazarte (Integrante 3).
No es un archivo de pruebas: pytest no lo ejecuta.
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, CUENTAS


PAUSA = 2
