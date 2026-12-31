import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from audit import audit


class Audit(unittest.TestCase):
    def test_example(self):
        base = Path(__file__).parent / 'examples'
        report = audit(base/'chapters', base/'outlines', minimum=10, maximum=30)
        self.assertIn('缺章：2', report['issues'])
        self.assertTrue(any('重复正文' in s for s in report['issues']))
        self.assertEqual(report['chapters'][1]['delta'], -14)

    def test_numbers(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)
            for file in ('第10章.txt', '010.md'):
                (p/file).write_text('# 标题\n海 风。', encoding='utf-8-sig')
            result = audit(p, start=10, end=11, minimum=3, maximum=3)
            self.assertEqual(result['chapters'][0]['count'], 3)
            self.assertIn('缺章：11', result['issues'])
            self.assertTrue(any('重复编号' in s for s in result['issues']))

    def test_empty(self):
        with TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                audit(Path(folder))
