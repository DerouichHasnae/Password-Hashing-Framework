import unittest
import hashlib
import os

from src.algorithmes.algo_scrypt import hash_password, verify_password


class TestScrypt(unittest.TestCase):
    def test_mot_de_passe_correct(self):
        h = hash_password("Test123!")
        self.assertTrue(verify_password("Test123!", h))

    def test_mot_de_passe_incorrect(self):
        h = hash_password("Test123!")
        self.assertFalse(verify_password("Wrong123", h))

    def test_salt_aleatoire(self):
        h1 = hash_password("Test123!")
        h2 = hash_password("Test123!")
        self.assertNotEqual(h1, h2)

    def test_hash_invalide(self):
        self.assertFalse(verify_password("Test123!", "invalid"))

    def test_nouveaux_parametres(self):
        h = hash_password("Test123!")
        self.assertTrue(h.startswith("scrypt:16384:8:5:"))

    def test_ancien_format(self):
        salt = os.urandom(16)

        derived = hashlib.scrypt(b"Test123!", salt=salt, n=2**14, r=8, p=1, dklen=32)

        ancien_hash = salt.hex() + ":" + derived.hex()

        self.assertTrue(verify_password("Test123!", ancien_hash))

    def test_parametres_invalides(self):
        h = hash_password("Test123!")
        h = h.replace("scrypt:16384:", "scrypt:999999999:")

        self.assertFalse(verify_password("Test123!", h))


if __name__ == "__main__":
    unittest.main()
