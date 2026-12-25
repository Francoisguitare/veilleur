"""Versions légères des pantins (peinture recuite), à figer ensuite dans des poses. LEGER=.27 TEXN=512 python legers.py pantin_a|pantin_b"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast
{'pantin_a': lambda: cast.pantin('leger_a', 0), 'pantin_b': lambda: cast.pantin('leger_b', 1, 3)}[sys.argv[1]]()
