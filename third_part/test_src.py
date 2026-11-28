import json
import os
from src import parse_categories


def test_parse_categories():
    categories = parse_categories()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    expected_path = os.path.join(base_dir, "expected_categories.json")
    with open(expected_path, encoding="utf-8") as f:
        expected_categories = json.load(f)
    assert categories == expected_categories
