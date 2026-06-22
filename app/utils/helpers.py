"""Utilitários de interface gráfica."""
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from typing import Optional
from pathlib import Path


def center_window(window: tk.Tk | ctk.CTk | ctk.CTkToplevel,
                  width: int, height: int):
    """Centraliza uma janela na tela."""
    window.update_idletasks()
    sw = window.winfo_screenwidth()
    sh = window.winfo_screenheight()
    x = (sw - width) // 2
    y = (sh - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")


def show_message(parent, title: str, message: str, kind: str = "info"):
    """Exibe messagebox padrão."""
    if kind == "error":
        messagebox.showerror(title, message, parent=parent)
    elif kind == "warning":
        messagebox.showwarning(title, message, parent=parent)
    else:
        messagebox.showinfo(title, message, parent=parent)


def ask_confirm(parent, title: str, message: str) -> bool:
    """Solicita confirmação do usuário."""
    return messagebox.askyesno(title, message, parent=parent)


def ask_yes_no_cancel(parent, title: str, message: str) -> Optional[bool]:
    """Retorna True=sim, False=não, None=cancelado."""
    return messagebox.askyesnocancel(title, message, parent=parent)


def bind_enter(widget, command):
    """Vincula a tecla Enter a um comando."""
    widget.bind("<Return>", lambda e: command())


def get_app_icon_path() -> Optional[str]:
    """Gera e retorna o caminho do ícone .ico do aplicativo."""
    img_dir = Path(__file__).parent.parent.parent / "IMG"
    logo_path = img_dir / "Logo 1 da igreja.png"
    ico_path = img_dir / "app_icon.ico"
    if not ico_path.exists() and logo_path.exists():
        try:
            from PIL import Image
            img = Image.open(logo_path).convert("RGBA")
            img.save(str(ico_path), format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
        except Exception:
            return None
    return str(ico_path) if ico_path.exists() else None
