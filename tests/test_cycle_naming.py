import unittest

from shapeharness import cli


class SuggestNextCycleTest(unittest.TestCase):
    def test_incrementa_versao(self):
        self.assertEqual(cli._suggest_next_cycle("v2"), "v3")

    def test_sem_versao_acrescenta_sufixo(self):
        self.assertEqual(cli._suggest_next_cycle("mvp"), "mvp-2")


if __name__ == "__main__":
    unittest.main()