import unittest
from src.algorithmes import algo_argon2


class TestArgon2(unittest.TestCase):
    # Vérifier un mot de passe correct
    def test_password_correct(self):
        h = algo_argon2.hash_password("Test123")
        self.assertTrue(algo_argon2.verify_password("Test123", h))

    # Vérifier un mot de passe incorrect
    def test_password_incorrect(self):
        h = algo_argon2.hash_password("Test123")
        self.assertFalse(algo_argon2.verify_password("Wrong123", h))

    # Vérifier la génération aléatoire du salt
    def test_salt_aleatoire(self):
        h1 = algo_argon2.hash_password("Test123")
        h2 = algo_argon2.hash_password("Test123")
        self.assertNotEqual(h1, h2)

    # Vérifier le rejet d'un hash invalide
    def test_hash_invalide(self):
        self.assertFalse(algo_argon2.verify_password("Test123", "hash_invalide"))

    # Vérifier la configuration des paramètres
    def test_parametres(self):
        h = algo_argon2.hash_password("Test123", m=19456, t=3, p=2)
        self.assertIn("m=19456,t=3,p=2", h)
        self.assertTrue(algo_argon2.verify_password("Test123", h))

