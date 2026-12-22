import unittest
from src.algorithmes import algo_bcrypt


# Classe regroupant les tests de bcrypt
class TestBcrypt(unittest.TestCase):
    # Vérifier qu'un mot de passe correct est accepté
    def test_password_correct(self):
        h = algo_bcrypt.hash_password("Test123")
        self.assertTrue(algo_bcrypt.verify_password("Test123", h))

    # Vérifier qu'un mot de passe incorrect est refusé
    def test_password_incorrect(self):
        h = algo_bcrypt.hash_password("Test123")
        self.assertFalse(algo_bcrypt.verify_password("Wrong123", h))

    # Vérifier que le salt génère deux hash différents
    def test_salt_aleatoire(self):
        h1 = algo_bcrypt.hash_password("Test123")
        h2 = algo_bcrypt.hash_password("Test123")
        self.assertNotEqual(h1, h2)

    # Vérifier le rejet des mots de passe dépassant 72 octets
    def test_password_trop_long(self):
        with self.assertRaises(ValueError):
            algo_bcrypt.hash_password("A" * 73)

    # Vérifier le rejet d'un hash invalide sans crash
    def test_hash_invalide(self):
        self.assertFalse(algo_bcrypt.verify_password("Test123", "hash_invalide"))
