VALIDO = ['Mesa', '500', '2027-12-24']
INVALIDO = ['Mesa', '-1', '2027-12-24']
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

class Teste(unittest.TestCase):

    def test_fluxo(self):
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / 'dados.json'

            def run(*args):
                return subprocess.run([sys.executable, '-X', 'utf8', 'app.py', '--arquivo', str(arq), *args], capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(run('listar').returncode, 0)
            self.assertNotEqual(run('adicionar', *INVALIDO).returncode, 0)
            self.assertFalse(arq.exists())
            self.assertEqual(run('adicionar', *VALIDO).returncode, 0)
            self.assertEqual(len(json.loads(arq.read_text(encoding='utf-8'))), 1)
            self.assertNotEqual(run('excluir', '0').returncode, 0)
            self.assertEqual(run('excluir', '1').returncode, 0)
            self.assertEqual(json.loads(arq.read_text(encoding='utf-8')), [])
            arq.write_text('[{"objeto":"Amostra","valor":"10","garantia":"2028-02-29"}]', encoding='utf-8')
            original = arq.read_bytes()
            self.assertNotEqual(run('adicionar', *VALIDO).returncode, 0)
            self.assertEqual(arq.read_bytes(), original)
            arq.write_text('[{"objeto":"Amostra legada","valor":1e308,"garantia":"2028-02-29"}]', encoding='utf-8')
            self.assertIn('Valor total: 1' + '0' * 308 + '.00', run('listar').stdout)
            acrescentado = run('adicionar', 'Amostra nova', '0.10', '2028-02-29')
            self.assertEqual(acrescentado.returncode, 0, acrescentado.stderr)
            self.assertIn('Valor total: 1' + '0' * 308 + '.10', acrescentado.stdout)
if __name__ == '__main__':
    unittest.main()
