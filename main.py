"""
Biblioteca Betel — Sistema de Gestão de Acervo
Igreja Batista Betel de Mesquita

Ponto de entrada da aplicação.
Execute: python main.py
"""
import sys
import os

# Garante que o diretório raiz do projeto esteja no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.controllers.app_controller import AppController


def main():
    app = AppController()
    app.run()


if __name__ == "__main__":
    main()
