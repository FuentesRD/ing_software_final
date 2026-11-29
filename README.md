# Sistema de Gestión de Biblioteca Escolar

Proyecto final de Ingeniería de Software · Agosto–Diciembre 2026

## Equipo
- Diego
- Alvaro
- Samanta
- Ricardo

## Stack
Python 3.13 · Django 5.2 · MySQL 8.4 (Docker) · Bootstrap 5 · Visual Paradigm

## Estructura del repositorio
```
CLAUDE.md        Instrucciones del proyecto para Claude Code
docs/            Requerimientos, diagramas UML (.vpp) y diseño de BD
  bd/            esquema_bd_biblioteca.html (referencia principal) y modelo ER original
docker/          Configuración de MySQL en Docker        
biblioteca/      Configuración de Django                  
cuentas/, catalogo/, prestamos/, multas/, ...  Apps        
```
## Funcionalidades del sistema

El sistema permite administrar una biblioteca escolar mediante
tres roles: estudiante, profesor y bibliotecario.

| Aplicación | Funcionalidades |
|---|---|
| `cuentas` | Autenticación, roles, administración de usuarios, bloqueos e importación CSV |
| `catalogo` | Libros, ejemplares, autores, editoriales, categorías y sugerencias |
| `prestamos` | Solicitudes, préstamos, devoluciones, renovaciones, reservas y políticas |
| `multas` | Multas por retraso, pérdida o daño, pagos y condonaciones |
| `notificaciones` | Avisos de multas, vencimientos y reservas disponibles |
| `reportes` | Préstamos por periodo, libros más solicitados, vencimientos y multas |

## Plan de trabajo
El reparto de tareas, los contratos entre apps y el calendario están en
[`PLAN_DE_TRABAJO.md`](PLAN_DE_TRABAJO.md).

## Flujo de trabajo con Git
| Rama | Uso |
|---|---|
| `main` | Solo versiones entregadas (etiquetas `entrega-1`, `entrega-2`, ...) |
| `develop` | Integración del trabajo diario |
| `feature/<tarea>` | Una rama por tarea, sale de `develop` y regresa por Pull Request |

1. `git switch develop && git pull`
2. `git switch -c feature/mi-tarea`
3. Commits pequeños con prefijo: `feat:`, `fix:`, `docs:`, `test:`, `chore:`
4. `git push -u origin feature/mi-tarea` y abrir PR hacia `develop`
5. Otro integrante revisa y aprueba el PR

## Instalación y ejecución

## Levantar la base de datos con Docker

### Requisitos

- Docker Desktop instalado y funcionando.
- Docker Compose.
- Archivo `.env` configurado.

### Configuración

1. Copiar las variables de entorno:

   cp .env.example .env

2. Abrir `.env` y configurar DB_PASSWORD y
   DB_ROOT_PASSWORD con contraseñas seguras.

3. Iniciar MySQL:

   docker compose up -d

4. Verificar el contenedor:

   docker compose ps

5. Conectarse a MySQL:

   docker compose exec db mysql -u biblioteca_app -p biblioteca

### Bases de datos

- biblioteca: base principal para migraciones de Django.
- biblioteca_modelo: referencia del profesor con 18 tablas.
- test_biblioteca: base que Django crea durante las pruebas.

### Scripts de inicialización

Los archivos de docker/mysql/init/ configuran:

- 01_permisos.sql: permisos para pruebas y lectura.
- 02_modelo_referencia.sql: modelo SQL del profesor.

Los scripts se ejecutan automáticamente solo cuando
MySQL inicializa un volumen de datos vacío.

### Importante

No subir el archivo .env al repositorio.

No ejecutar docker compose down -v si se desean
conservar los datos de MySQL.

### Requisitos

- Python 3.13.
- Docker Desktop funcionando.
- Herramientas para instalar mysqlclient.

En macOS:

    brew install mysql-client pkg-config
    export PKG_CONFIG_PATH="$(brew --prefix mysql-client)/lib/pkgconfig"

En WSL/Linux (Ubuntu/Debian):

    sudo apt install python3-dev default-libmysqlclient-dev build-essential pkg-config

### Entorno virtual

Desde la raíz del repositorio, en macOS:

    python3.13 -m venv .venv
    source .venv/bin/activate

En Windows PowerShell:

    py -3.13 -m venv .venv
    .venv\Scripts\Activate.ps1

En WSL/Linux, con Python 3.13 instalado:

    python3.13 -m venv .venv
    source .venv/bin/activate

Con el entorno activo:

    python -m pip install -r requirements.txt

### Variables de entorno

Copiar .env.example como .env, si todavía no existe.
En macOS o WSL/Linux:

    cp .env.example .env

En PowerShell:

    Copy-Item .env.example .env

Configurar las contraseñas y el puerto de MySQL.
Generar una SECRET_KEY y copiar el resultado al .env:

    python -c "import secrets; print(secrets.token_urlsafe(50))"

Para desarrollo, usar DEBUG=True. No subir .env a Git.

### Iniciar el proyecto

    docker compose up -d
    docker compose ps

Esperar a que MySQL aparezca saludable y ejecutar:

    python manage.py migrate
    python manage.py runserver

Abrir http://127.0.0.1:8000/.
Detener el servidor con Ctrl+C.

El proyecto usa cuentas.Usuario como usuario personalizado.
Los correos de desarrollo se muestran en la terminal.

## Datos de prueba

Con MySQL iniciado y las migraciones aplicadas:

```bash
python manage.py cargar_datos_prueba
```

El comando proporciona usuarios, libros, ejemplares, préstamos
y reservas de demostración.

Una vez integrado el PR #35, también genera ejemplos de multas
pendientes, pagadas y condonadas, así como notificaciones.
La carga está diseñada para evitar duplicar sus ejemplos
cuando se ejecuta varias veces.

### Cuentas de demostración

| Rol | Usuarios |
|---|---|
| Bibliotecario | `biblio1` |
| Profesor | `prof1` a `prof5` |
| Estudiante | `est01` a `est20` |

Contraseña común para las cuentas de demostración:

`biblioteca2026`

Estas credenciales son exclusivamente para desarrollo y pruebas.
No deben utilizarse en producción.

## Procesamiento de vencimientos

Para procesar préstamos vencidos, solicitudes expiradas,
reservas expiradas y recordatorios dentro de la aplicación:

```bash
python manage.py procesar_vencimientos
```

El comando se ejecuta manualmente. Para una instalación
permanente, debe configurarse un programador externo que
lo ejecute periódicamente.

## Pruebas automatizadas

Comprobar la configuración de Django:

```bash
python manage.py check
```

Ejecutar todas las pruebas:

```bash
python manage.py test
```

Ejecutar las pruebas del paquete de multas:

```bash
python manage.py test multas
```

Django utiliza una base de datos temporal de pruebas y
la elimina al terminar. Las pruebas no deben ejecutarse
contra una base de producción.

## Documentación del proyecto

- `docs/requerimientos/`: especificación de requerimientos.
- `docs/uml/`: diagramas UML exportados y archivos editables disponibles.
- `docs/bd/`: documentación de la base de datos.
- `docs/pantallas/`: capturas del sistema.
- `docs/integrado/index.html`: documento integrado del proyecto.
- `PLAN_DE_TRABAJO.md`: responsabilidades e integración.

El documento integrado puede abrirse en un navegador e
imprimirse como PDF para la entrega.

## Consideraciones de seguridad

- No subir `.env`, contraseñas reales ni secretos a Git.
- Usar las credenciales de demostración únicamente en desarrollo.
- Configurar `DEBUG=False` en una instalación de producción.
- No ejecutar `docker compose down -v` si se desea conservar
  la base de datos.
