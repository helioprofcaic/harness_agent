import os
import sys

# Garante que src esteja no path para imports rodarem corretamente da pasta raiz
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

# Usar pytest-mock e definições base de configuração aqui.
