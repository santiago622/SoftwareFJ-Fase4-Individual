# Software FJ - Fase 4 (entrega individual)

**Curso:** Programación (213023) - UNAD
## Integrantes

- **Santiago Pérez Lozada** — desarrollo individual del proyecto.

- **Modalidad:** entrega individual extemporánea autorizada por el tutor.
- **Ejercicio:** 1. Sistema Integral de Gestión de Clientes, Servicios y Reservas.
- **Lenguaje:** Python 3.10 o superior.
- **Interfaz:** Tkinter, con todos los textos visibles en inglés.

## Descripción

Software FJ permite registrar clientes, administrar servicios y crear, confirmar, cancelar y procesar reservas. Los datos se conservan en listas y objetos mientras la aplicación está abierta. No se utiliza un motor de base de datos ni se guardan datos operativos en archivos; el archivo de texto se utiliza para registrar eventos y errores.

La aplicación incluye tres servicios especializados: reserva de salas, alquiler de equipos y asesoría especializada. Cada tipo valida su duración y calcula el subtotal de acuerdo con su regla de cobro.

## Requisitos

- Python 3.10 o superior.
- Tkinter disponible en la instalación de Python.
- No se requieren paquetes externos.

## Ejecución de la interfaz gráfica

Desde la carpeta del proyecto, ejecutar:

```bash
python3 main.py
```

En Windows también puede utilizarse:

```powershell
py main.py
```

La aplicación inicia con tres servicios de ejemplo para que se pueda probar la creación de reservas. En la pestaña **Services** también es posible registrar otros servicios y marcar uno como no disponible para comprobar el control de errores.

## Simulación de operaciones

Ejecutar:

```bash
python3 run_demo.py
```

El archivo ejecuta 31 escenarios válidos e inválidos. Incluye validación de clientes, registro de servicios, servicios no disponibles, reservas y transiciones de estado, variantes del cálculo de costos, datos numéricos no válidos y comprobación de continuidad después de errores. El proceso informa cuántos escenarios se comportaron como se esperaba.

## Pruebas automatizadas

Ejecutar:

```bash
python3 -m unittest discover -s tests -v
python3 tools/gui_smoke_check.py
```

El último comando realiza una comprobación básica de la interfaz gráfica y de una operación inválida controlada. En Linux sin entorno gráfico se puede ejecutar con `xvfb-run -a python3 tools/gui_smoke_check.py`. Las pruebas cubren las colecciones internas, validaciones, duplicados, cálculo polimórfico, variantes de costos, excepciones encadenadas y ciclo de vida de una reserva.

## Organización del proyecto

```text
SoftwareFJ_Fase4_Individual/
├── main.py
├── run_demo.py
├── requirements.txt
├── README.md
├── GITHUB_INSTRUCTIONS.md
├── software_fj/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── gui.py
│   ├── logging_config.py
│   ├── manager.py
│   ├── models.py
│   ├── reservations.py
│   └── services.py
├── tests/
│   └── test_software_fj.py
├── tools/
│   └── gui_smoke_check.py
└── logs/
    └── software_fj.log  (se genera y actualiza al ejecutar el programa)
```

## Aplicación de programación orientada a objetos

- **Abstracción:** `Entity` y `Servicio` son clases abstractas. `Service` se conserva como alias en inglés para el uso interno de la aplicación.
- **Encapsulación:** `Cliente` mantiene nombre, correo y teléfono en atributos privados con doble guion bajo (`__name`, `__email` y `__phone`); las propiedades controlan su lectura y modificación mediante validaciones. `Client` es su alias en inglés para la interfaz.
- **Colecciones internas:** el administrador conserva listas privadas (`_clients`, `_services` y `_reservations`) y entrega vistas de solo lectura en forma de tuplas.
- **Herencia:** `RoomReservationService`, `EquipmentRentalService` y `ConsultingService` heredan de `Servicio`.
- **Polimorfismo:** cada tipo de servicio implementa su propia descripción, validación de duración y cálculo de subtotal.
- **Variantes de cálculo:** `calculate_cost()` admite llamadas con duración; duración y descuento; o duración, descuento e impuesto. Las firmas se documentan con `typing.overload` y se completan con una implementación que recibe parámetros opcionales. La documentación de Python aclara que las definiciones decoradas con `@overload` describen las firmas para analizadores de tipos y que la implementación sin ese decorador es la que se ejecuta en tiempo de ejecución.
- **Reservas:** `Reserva` relaciona cliente, servicio, duración, costo y estado, y controla las transiciones pendiente, confirmada, cancelada y completada. `Reservation` es su alias en inglés.

## Manejo de excepciones y registros

El proyecto define una jerarquía de excepciones propias a partir de `FJError`. Los métodos de gestión utilizan `try/except`, `else` y `finally`; la interfaz incorpora un control adicional para errores inesperados en los eventos de Tkinter. El encadenamiento se realiza con `raise ... from ...` cuando una conversión o búsqueda produce una causa original que debe conservarse.

Los eventos y errores se registran en `logs/software_fj.log` mediante el módulo estándar `logging` y un archivo rotativo. Las marcas de tiempo se muestran en la zona horaria de Colombia. Los errores de validación se muestran al usuario y las operaciones posteriores pueden continuar sin cerrar la aplicación.

## Repositorio

**URL del repositorio:** https://github.com/santiago622/SoftwareFJ-Fase4-Individual

Nombre sugerido: `SoftwareFJ-Fase4-Individual`.

## Nota sobre la entrega individual

El proyecto se presenta de forma individual, de acuerdo con las condiciones de entrega extemporánea comunicadas por el tutor para el 28 de noviembre de 2026. No se afirma participación de cinco integrantes ni se presenta como completado el criterio de colaboración.

## Declaración de uso de inteligencia artificial

Se utilizó ChatGPT como herramienta de apoyo para organizar la estructura inicial del proyecto, revisar partes del código, proponer casos de prueba y preparar una primera versión de la documentación. El estudiante debe verificar, ejecutar, revisar y comprender el contenido entregado, y es responsable de su presentación y sustentación.

## Referencias

Cuevas Álvarez, A. (2016). *Python 3: curso práctico* (pp. 373-385). RA-MA Editorial. https://elibro-net.bibliotecavirtual.unad.edu.co/es/ereader/unad/106404?page=373

Mishra, P. (2024). *Ultimate Git and GitHub for modern software development*. Orange Education Pvt. Ltd. https://research-ebsco-com.bibliotecavirtual.unad.edu.co/c/qcagk4/ebookviewer/pdf/fhmr6uslr5/section/lp_4

Romano, F., Baka, B., & Phillips, D. (2019). *Getting started with Python: Understand key data structures and use Python in object-oriented programming*. Packt Publishing. https://research-ebsco-com.bibliotecavirtual.unad.edu.co/linkprocessor/plink?id=b41fd66a-1134-3dcd-8dba-90f36451f08d

Silva, F. D. (2025). *Basics of using GitHub* [Objeto virtual de información]. Repositorio Institucional UNAD. https://repository.unad.edu.co/handle/10596/75882

Python Software Foundation. (2024). *typing — Support for type hints*. Python 3.12 documentation. https://docs.python.org/3.12/library/typing.html

Van Rossum, G., & Drake, F. L., Jr. (2024). *El tutorial de Python*. Python Software Foundation. https://docs.python.org/es/3.12/tutorial/errors.html

Zambrano, J. P. (2025). *Introducción al uso de GitHub* [Objeto virtual de información]. Repositorio Institucional UNAD. https://repository.unad.edu.co/handle/10596/75876
