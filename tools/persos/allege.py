"""python allege.py modèle triangles sortie … : version légère d'un meuble, même image"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bl, figer
bl.reset()
A = sys.argv[1:]
for i in range(0, len(A), 3): figer.alleger(A[i], int(A[i + 1]), A[i + 2])
