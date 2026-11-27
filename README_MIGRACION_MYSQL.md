# Migración de SQLite a MySQL

Este resumen explica los cambios realizados para que la aplicación utilice MySQL
en vez del archivo local SQLite.

## 1. Instalar el conector

Se agregó `mysql-connector-python` a [requirements.txt](./requirements.txt).
Con el entorno virtual activado, instala las dependencias:

```bash
python -m pip install -r requirements.txt
```

Usa el mismo intérprete de Python para instalar y ejecutar la aplicación.

## 2. Configurar la conexión

En [config/database.py](./config/database.py), `Database.get_connection()`
usa `mysql.connector.connect()` en vez de abrir `clinica.db` con `sqlite3`.
El servidor MySQL y la base de datos deben existir previamente, y el usuario
debe tener permisos para conectarse y crear tablas.

Configura estas variables en el archivo `.env` del proyecto o en el entorno,
sustituyendo los valores de ejemplo por los de tu servidor:

```dotenv
DB_HOST=localhost
DB_PORT=3306
DB_NAME=nombre_de_la_base
DB_USER=usuario_mysql
DB_PASSWORD=tu_contraseña
```

[config/settings.py](./config/settings.py) carga el archivo `.env` mediante
`python-dotenv`. No compartas ni subas credenciales reales al repositorio.
La conexión actual no configura opciones SSL explícitas; si tu servidor las
requiere, deberás configurar el conector de acuerdo con sus requisitos.

## 3. Adaptar la creación de tablas

`Database.init_db()` crea las tablas si no existen. Se adaptaron los tipos y la
sintaxis para MySQL, por ejemplo `AUTO_INCREMENT` en lugar de `AUTOINCREMENT`,
además del motor InnoDB y la codificación `utf8mb4`. Las claves foráneas se
mantienen en el esquema.

Crear las tablas **no copia los datos existentes** de `clinica.db`: si necesitas
conservarlos, debes migrarlos por separado. Tampoco modifica la estructura de
tablas MySQL que ya existan.

## 4. Adaptar las consultas

En los DAO de [departamentos](./models/departamento_dao.py),
[pacientes](./models/paciente_dao.py), [usuarios](./models/usuario_dao.py) y
[recetas](./models/receta_dao.py), las consultas parametrizadas usan `%s` en
lugar de `?`. Los valores siguen enviándose por separado a `cursor.execute()`.

Para leer columnas por nombre, los cursores de consulta usan
`conn.cursor(dictionary=True)`. En los DAO de usuarios y recetas, las
excepciones de `sqlite3` se reemplazaron por las de `mysql.connector`.

## 5. Ejecutar y comprobar

```bash
python main.py
```

Al iniciar, la aplicación se conecta a MySQL y crea las tablas que falten.
Para ejecutar las pruebas simuladas de los DAO, sin conectarse a MySQL:

```bash
python -m unittest discover -s tests -v
```

Estas pruebas no sustituyen una comprobación de extremo a extremo con un
servidor MySQL real.
