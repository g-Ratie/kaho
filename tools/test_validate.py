import unittest
from collections import defaultdict

import yaml

from summary import report, snapshot
from validate import DictionaryLoader, check


class DictionaryTests(unittest.TestCase):
    def validate(self, *entries):
        check(dict(name="test", version="1", layer="domain", license="MIT",
                   entries=list(entries)), "test.yaml", defaultdict(list))

    def test_case_and_alias(self):
        a = dict(surface="TSX", reading="エー", case_sensitive=True)
        b = dict(surface="tsx", reading="ビー", case_sensitive=True)
        self.validate(a, b)
        with self.assertRaises(ValueError):
            self.validate(a, dict(b, case_sensitive=False))
        with self.assertRaises(ValueError):
            self.validate(a, dict(b, aliases=["TSX"]))

    def test_bad_values(self):
        for patch in [dict(reading=" a"), dict(reading="a\nb"), dict(typo=1),
                      dict(aliases=[""]), dict(case_sensitive="false")]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                self.validate(dict(dict(surface="x", reading="a"), **patch))
        with self.assertRaises(yaml.YAMLError):
            yaml.load("x: 1\nx: 2", Loader=DictionaryLoader)

    def test_summary(self):
        old = snapshot([("a", "entries: [{surface: x, reading: a}]")])
        new = snapshot([("a", "entries: [{surface: x, reading: a, aliases: [z]}]")])
        self.assertIn("修正 1", report(old, new))
        self.assertIn("削除 1", report(old, {}))
        self.assertIn("追加 1", report({}, new))
