"""
Script de verificação de dependências.
Execute: python verificar_instalacao.py
"""
import sys
import importlib

print("=" * 55)
print("  Biblioteca Betel — Verificação de Ambiente")
print("=" * 55)
print()

# Verifica versão do Python
major, minor = sys.version_info[:2]
print(f"Python: {sys.version.split()[0]}", end="  ")
if major == 3 and minor >= 10:
    print("✓ OK")
else:
    print("✗ REQUER Python 3.10+")
print()

# Dependências necessárias
DEPS = [
    ("customtkinter", "CustomTkinter"),
    ("bcrypt",        "bcrypt"),
    ("matplotlib",    "Matplotlib"),
    ("PIL",           "Pillow"),
    ("sqlite3",       "SQLite3 (built-in)"),
    ("tkinter",       "Tkinter (built-in)"),
]

all_ok = True
for module, label in DEPS:
    try:
        mod = importlib.import_module(module)
        ver = getattr(mod, "__version__", "ok")
        print(f"  ✓ {label:30s} {ver}")
    except ImportError:
        print(f"  ✗ {label:30s} NÃO INSTALADO")
        all_ok = False

print()
if all_ok:
    print("✓ Todas as dependências estão instaladas!")
    print()
    print("Para iniciar a aplicação:")
    print("  python main.py")
    print("  — ou dê duplo clique em: iniciar.bat")
else:
    print("✗ Instale as dependências ausentes:")
    print("  pip install customtkinter bcrypt matplotlib Pillow")
    print("  — ou dê duplo clique em: instalar.bat")
print()
print("=" * 55)

input("Pressione Enter para sair...")
