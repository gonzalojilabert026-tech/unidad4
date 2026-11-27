import unittest
from unittest.mock import MagicMock, patch

from models.paciente import Paciente
from models.paciente_dao import PacienteDAO
from models.receta import Receta
from models.receta_dao import RecetaDAO
from models.usuario import Usuario
from models.usuario_dao import UsuarioDAO


class MySQLDAOTests(unittest.TestCase):
    def setUp(self):
        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value
        self.cursor.lastrowid = 1
        self.cursor.rowcount = 1
        self.connection.cursor.side_effect = self.make_cursor
        self.cursor.execute.side_effect = self.check_parameters
        self.patcher = patch(
            "config.database.Database.get_connection", return_value=self.connection
        )
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def make_cursor(self, *args, **kwargs):
        return self.cursor

    def check_parameters(self, sql, params=()):
        self.assertNotIn("?", sql)
        self.assertEqual(sql.count("%s"), len(params))

    def test_usuario_create_and_read(self):
        usuario = Usuario("test", "a" * 64, "Usuario Prueba")
        self.assertTrue(UsuarioDAO.crear(usuario))
        self.cursor.fetchone.return_value = {
            "id_usuario": 1, "username": "test", "password_hash": "a" * 64,
            "nombre_completo": "Usuario Prueba", "rol": "Operador",
        }
        self.assertEqual(UsuarioDAO.obtener_por_username("TEST").username, "test")
        self.connection.cursor.assert_called_with(dictionary=True)

    def test_paciente_create_and_read(self):
        paciente = Paciente("123", "Paciente Prueba", 30, "Fonasa")
        self.assertTrue(PacienteDAO.crear(paciente))
        self.cursor.fetchone.return_value = {
            "rut": "123", "nombre": "Paciente Prueba", "edad": 30,
            "prevision": "Fonasa", "id_departamento": None,
        }
        self.assertEqual(PacienteDAO.obtener_por_rut("123").nombre, "Paciente Prueba")
        self.connection.cursor.assert_called_with(dictionary=True)

    def test_receta_insert_and_read(self):
        dao = RecetaDAO()
        receta = Receta("123", "Medicamento", "1 dosis")
        self.assertEqual(dao.insertar(receta), 1)
        self.cursor.fetchall.return_value = [{
            "id_receta": 1, "rut_paciente": "123", "nombre_medicamento": "Medicamento",
            "principio_activo": "", "dosis": "1 dosis", "indicaciones": "",
            "fecha_emision": "2026-01-01",
        }]
        self.assertEqual(dao.obtener_por_paciente("123")[0].dosis, "1 dosis")
        self.connection.cursor.assert_called_with(dictionary=True)


if __name__ == "__main__":
    unittest.main()
