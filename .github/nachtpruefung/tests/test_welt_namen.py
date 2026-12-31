import importlib.util, os, unittest

W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'werkzeuge')


def lade(name, pfad):
    s = importlib.util.spec_from_file_location(name, pfad); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


class WeltNamen(unittest.TestCase):
    def test_nur_sichere_abweichungen(self):
        m = lade('welt_namen', os.path.join(W, 'welt_namen.py'))
        r = [('Anna', 2, 'w', ''), ('Anna', 0, 'w', ''), ('Kai', 1, 'm', ''), ('Witt', 9, 'nach', '')]
        d = m.pruefen(r, {'Anna': 2, 'Kai': 2, 'Peter G.': 1, 'Hidde': 1}, {'Witt': 6, 'von Ehrenfeld': 7})
        self.assertEqual([x['name'] for x in d['zaehler_abweichend']], ['Kai'])
        self.assertEqual([x['name'] for x in d['ohne_registereintrag']], ['Hidde'])
        self.assertEqual([x['name'] for x in d['gesperrt_oder_drueber']], ['Witt'])


class FuhrparkKennung(unittest.TestCase):
    def test_kennungen(self):
        m = lade('fuhrpark', os.path.join(W, 'fuhrpark', 'scripts', 'fuhrpark.py'))
        for k in ('1/46-1', '22/51', '79/85/2'): self.assertTrue(m.KENNUNG.match(k), k)
        for k in ('LF 20', 'MTW 1/2 t', '1/2 t Anhänger'): self.assertFalse(m.KENNUNG.match(k), k)


if __name__ == '__main__': unittest.main()
