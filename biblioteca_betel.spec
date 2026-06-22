# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec para gerar BibliotecaBetel.exe
Execute: pyinstaller biblioteca_betel.spec
"""
import sys
from pathlib import Path

ROOT = Path(SPECPATH)

a = Analysis(
    [str(ROOT / 'main.py')],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / 'IMG'),              'IMG'),
        (str(ROOT / 'app' / 'themes'),   'app/themes'),
        (str(ROOT / 'database'),         'database'),
    ],
    hiddenimports=[
        'customtkinter',
        'PIL',
        'PIL._tkinter_finder',
        'bcrypt',
        'matplotlib',
        'matplotlib.backends.backend_tkagg',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='BibliotecaBetel',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # sem janela de console
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / 'IMG' / 'icon.ico'),
)
