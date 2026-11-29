# Publicar el proyecto en GitHub

1. Iniciar sesión en https://github.com y seleccionar **New repository**.
2. Usar el nombre `SoftwareFJ-Fase4-Individual`.
3. Seleccionar la visibilidad solicitada por el tutor. Si no hay instrucción distinta, se puede crear como público para facilitar la revisión.
4. No inicializar el repositorio con README, `.gitignore` ni licencia: esos archivos ya están en esta carpeta.
5. Abrir Terminal en la carpeta `SoftwareFJ_Fase4_Individual` y ejecutar los comandos siguientes, reemplazando `TU_USUARIO` por el nombre de usuario de GitHub:

```bash
git init
git add .
git status
git commit -m "Add Software FJ Phase 4 individual project"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/SoftwareFJ-Fase4-Individual.git
git push -u origin main
```

6. Abrir la URL del repositorio y confirmar que aparecen `main.py`, `run_demo.py`, `README.md`, `software_fj/` y `tests/`.
7. Editar el README y el informe para agregar la URL real del repositorio.
8. Antes de enviar, volver a ejecutar las pruebas y la simulación, y confirmar que la versión que quedó en GitHub es la misma que se comprobó localmente.

## Verificación local previa al envío

```bash
python3 -m unittest discover -s tests -v
python3 run_demo.py
python3 main.py
```

El último comando abre la interfaz gráfica. La revisión debe hacerse con la ventana visible y comprobando los tres apartados: Clients, Reservations y Services.
