# Pruebas automatizadas con Selenium (Python)

Aplicación web de tareas (login + CRUD) hecha con Flask y SQLite, y pruebas automatizadas con
Selenium WebDriver y pytest. Proyecto de Programación III.

## Requisitos
- Python 3.10 o superior
- Google Chrome (Selenium Manager descarga el driver automáticamente)

## Instalación
```bash
python -m venv venv
venv\Scripts\activate        # En Windows
pip install -r requirements.txt
```

## Probar la aplicación a mano
```bash
python -m app.app            # http://localhost:5000
```
Usuario: `admin` · Contraseña: `Admin123!`

## Ejecutar las pruebas
```bash
pytest                       # abre Chrome y ejecuta las 15 pruebas
set SLOW=0.8 && pytest       # más lento, útil para grabar el video (Windows)
set HEADLESS=1 && pytest     # sin abrir ventana
```
Al terminar se generan:
- `reports/reporte.html`: reporte con el resultado de cada prueba y su captura.
- `reports/screenshots/`: una captura automática por cada escenario.

## Cobertura
| Historia | Camino feliz | Prueba negativa | Prueba de límites |
|---|---|---|---|
| HU-1 Inicio de sesión | credenciales válidas | clave incorrecta | usuario de 256 caracteres |
| HU-2 Crear tarea | tarea nueva | título vacío | título de 100 y 101 caracteres |
| HU-3 Listar y buscar | aparece en la lista | búsqueda sin resultados | título de 100 caracteres completo |
| HU-4 Editar tarea | cambiar título | título vacío | título de 101 y 100 caracteres |
| HU-5 Eliminar tarea | eliminar con confirmación | cancelar confirmación | borrar todas deja lista vacía |

## Estructura
```
app/      Aplicación Flask (rutas y plantillas)
tests/    Pruebas Selenium (una por historia) y funciones auxiliares
reports/  Reporte HTML y capturas generadas
```
