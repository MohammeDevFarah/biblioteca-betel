"""Tela de backup do banco de dados."""
import tkinter as tk
import customtkinter as ctk

from app.themes.betel_theme import *
from app.views.widgets import PrimaryButton, TitleLabel, GoldSeparator, Toast
from app.utils.helpers import show_message


class BackupView(ctk.CTkFrame):
    def __init__(self, master, backup_svc):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.backup_svc = backup_svc
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        TitleLabel(header, text="💾  Backup").pack(side="left")
        PrimaryButton(header, text="＋  Realizar Backup",
                      command=self._do_backup).pack(side="right")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        # Info
        info = ctk.CTkFrame(self, fg_color=INFO_BG, corner_radius=8,
                            border_width=1, border_color=INFO)
        info.grid(row=2, column=0, sticky="ew", padx=24, pady=(16, 0))
        ctk.CTkLabel(info,
                     text="ℹ  Os backups são cópias do banco de dados SQLite salvas localmente na pasta 'backups/'.",
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=INFO).pack(padx=16, pady=10, anchor="w")

        # Lista de backups
        list_frame = ctk.CTkFrame(self, fg_color=BG_MEDIUM, corner_radius=10,
                                   border_width=1, border_color=BORDER_COLOR)
        list_frame.grid(row=3, column=0, sticky="nsew", padx=24, pady=(12, 16))
        self.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(list_frame, text="Backups Existentes",
                     font=ctk.CTkFont(FONT_FAMILY, 13, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=16, pady=(12, 4))
        GoldSeparator(list_frame).pack(fill="x", padx=16, pady=(0, 8))

        self.list_container = ctk.CTkScrollableFrame(list_frame, fg_color="transparent")
        self.list_container.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self._load_backups()

    def _load_backups(self):
        for w in self.list_container.winfo_children():
            w.destroy()

        backups = self.backup_svc.list_backups()
        if not backups:
            ctk.CTkLabel(self.list_container, text="Nenhum backup encontrado.",
                         text_color=TEXT_SECONDARY,
                         font=ctk.CTkFont(FONT_FAMILY, 11)).pack(pady=20)
            return

        for i, bk in enumerate(backups):
            bg = BG_LIGHT if i % 2 == 0 else "transparent"
            row = ctk.CTkFrame(self.list_container, fg_color=bg, corner_radius=6)
            row.pack(fill="x", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text="💾",
                         font=ctk.CTkFont(size=18)).grid(row=0, column=0, padx=12, pady=8)
            ctk.CTkLabel(row, text=bk["name"],
                         font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_PRIMARY,
                         anchor="w").grid(row=0, column=1, sticky="w", pady=(8, 0))
            ctk.CTkLabel(row,
                         text=f"Criado em: {bk['modified']}  |  Tamanho: {bk['size']}",
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_SECONDARY,
                         anchor="w").grid(row=1, column=1, sticky="w", pady=(0, 8))

    def _do_backup(self):
        ok, msg = self.backup_svc.create_backup()
        if ok:
            self._load_backups()
            Toast.show(self.winfo_toplevel(), "Backup realizado com sucesso!")
        else:
            show_message(self, "Erro", msg, "error")
