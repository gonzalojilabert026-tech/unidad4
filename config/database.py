import os

import mysql.connector

# La importación carga el .env del proyecto mediante python-dotenv.
from config.settings import Settings


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get_connection(self):
        # MySQL usa un servidor y credenciales, en lugar del archivo local de SQLite.
        required = (
            "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER",
            "DB_PASSWORD",
        )
        missing = [name for name in required if not os.getenv(name)]
        if missing:
            raise RuntimeError("Faltan variables de base de datos: " + ", ".join(missing))

        return mysql.connector.connect(
            host=os.environ["DB_HOST"],
            port=int(os.environ["DB_PORT"]),
            database=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connection_timeout=10,
        )

    def init_db(self) -> None:
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            try:
                # El esquema usa AUTO_INCREMENT e InnoDB, propios de MySQL.
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS departamento (
                        id_departamento INT PRIMARY KEY AUTO_INCREMENT,
                        nombre VARCHAR(255) NOT NULL,
                        piso INT NOT NULL
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS paciente (
                        rut VARCHAR(32) PRIMARY KEY,
                        nombre VARCHAR(255) NOT NULL,
                        edad INT NOT NULL,
                        prevision VARCHAR(255) NOT NULL,
                        id_departamento INT,
                        FOREIGN KEY (id_departamento)
                            REFERENCES departamento(id_departamento) ON DELETE SET NULL
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS receta (
                        id_receta INT PRIMARY KEY AUTO_INCREMENT,
                        rut_paciente VARCHAR(32) NOT NULL,
                        nombre_medicamento VARCHAR(255) NOT NULL,
                        principio_activo TEXT,
                        dosis TEXT NOT NULL,
                        indicaciones TEXT,
                        fecha_emision VARCHAR(32) NOT NULL,
                        FOREIGN KEY (rut_paciente)
                            REFERENCES paciente(rut) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usuario (
                        id_usuario INT PRIMARY KEY AUTO_INCREMENT,
                        username VARCHAR(191) NOT NULL UNIQUE,
                        password_hash VARCHAR(64) NOT NULL,
                        nombre_completo VARCHAR(255) NOT NULL,
                        rol VARCHAR(32) NOT NULL
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin
                """)
                conn.commit()
            finally:
                cursor.close()
        finally:
            conn.close()
