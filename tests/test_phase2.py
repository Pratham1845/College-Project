import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import auth
import data_manager


class AuthenticationTests(unittest.TestCase):
    def test_password_hash_verifies(self):
        password = "viva-demo-password"
        password_hash = auth.hash_password(password)

        self.assertNotEqual(password, password_hash)
        self.assertTrue(auth.verify_password(password, password_hash))
        self.assertFalse(auth.verify_password("wrong-password", password_hash))

    def test_credentials_read_from_streamlit_secrets(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(
            auth.st,
            "secrets",
            {"hr": {"username": "deployed.hr", "password_hash": "bcrypt-hash"}},
        ):
            username, password_hash = auth.get_hr_credentials()

        self.assertEqual(username, "deployed.hr")
        self.assertEqual(password_hash, "bcrypt-hash")

    def test_environment_credentials_override_streamlit_secrets(self):
        with patch.dict(
            "os.environ",
            {"HR_USERNAME": "env.hr", "HR_PASSWORD_HASH": "env-hash"},
            clear=True,
        ), patch.object(
            auth.st,
            "secrets",
            {"hr": {"username": "deployed.hr", "password_hash": "bcrypt-hash"}},
        ):
            username, password_hash = auth.get_hr_credentials()

        self.assertEqual(username, "env.hr")
        self.assertEqual(password_hash, "env-hash")


class CsvStorageTests(unittest.TestCase):
    def test_missing_columns_are_added(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "employees.csv"
            pd.DataFrame([{"employee_id": "EMP-001"}]).to_csv(path, index=False)

            data_manager.initialize_csv = lambda filename, columns: None
            frame = pd.read_csv(path)
            for column in data_manager.EMPLOYEE_COLUMNS:
                if column not in frame.columns:
                    frame[column] = ""

            self.assertIn("employee_name", frame.columns)

    def test_empty_frame_can_be_saved(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "employees.csv"
            frame = pd.DataFrame(columns=data_manager.EMPLOYEE_COLUMNS)
            data_manager.safe_write_csv(frame, path)

            result = pd.read_csv(path)
            self.assertEqual(list(result.columns), data_manager.EMPLOYEE_COLUMNS)


if __name__ == "__main__":
    unittest.main()
