import tempfile
import unittest
from pathlib import Path

from json_diff import differences, load


class DiffTests(unittest.TestCase):
    def test_order_is_ignored(self):
        self.assertEqual(differences({'b': 2, 'a': 1}, {'a': 1, 'b': 2}), [])

    def test_escaped_pointer(self):
        self.assertEqual(differences({'a/b~': 1}, {'a/b~': 2})[0]['path'], '/a~1b~0')

    def test_boolean_is_not_number(self):
        self.assertEqual(len(differences(True, 1)), 1)

    def test_arrays(self):
        self.assertEqual(differences([1, 2], [1]), [{'kind': 'removed', 'path': '/1', 'before': 2}])
        self.assertEqual(differences([], [None]), [{'kind': 'added', 'path': '/0', 'after': None}])

    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'data.json'
            for content in ['{"x":1,"x":2}', '{"x":NaN}']:
                path.write_text(content)
                with self.assertRaises(ValueError):
                    load(path)


if __name__ == '__main__':
    unittest.main()
