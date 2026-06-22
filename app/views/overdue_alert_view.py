"""Painel de alerta de empréstimos em atraso exibido ao iniciar."""
import tkinter as tk
import customtkinter as ctk
from datetime import date

from app.themes.betel_theme import *
from app.utils.formatters import format_date, format_phone
from app.views.widgets import DangerButton, GoldSeparator


class OverdueAlertView(ctk.CTkToplevel):
    def __init__(self, parent, overdue_loans):
        super().__init__(parent)
        self.loans = overdue_loans

        self.title(f"⚠  Empréstimos em Atraso ({len(overdue_loans)})")
        self.configure(fg_color=BG_MEDIUM)

        # Associa ao parent sem bloquear interação
        self.transient(parent)
        # NÃO usa grab_set() para não impedir maximizar/usar a janela principal

        from app.utils.helpers import center_window
        center_window(self, 700, 520)
        self.resizable(True, True)
        self._build()

    def _build(self):
        # ── Cabeçalho ─────────────────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color=ERROR_BG, corner_radius=0)
        hdr.pack(fill="x")

        ctk.CTkLabel(
            hdr,
            text=f"⚠   {len(self.loans)} empréstimo(s) com devolução em atraso",
            font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
            text_color=ERROR
        ).pack(padx=24, pady=14, side="left")

        GoldSeparator(self).pack(fill="x")

        # ── Lista ──────────────────────────────────────────────────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        for i, loan in enumerate(self.loans):
            bg = "#2E1A1A" if i % 2 == 0 else BG_MEDIUM
            card = ctk.CTkFrame(scroll, fg_color=bg, corner_radius=8)
            card.pack(fill="x", padx=16, pady=(8, 0))
            card.grid_columnconfigure(1, weight=1)

            # Ícone + dias atraso
            dias = (date.today() - loan.data_prevista_devolucao).days \
                   if loan.data_prevista_devolucao else 0

            badge_fr = ctk.CTkFrame(card, fg_color=ERROR, corner_radius=6, width=56)
            badge_fr.grid(row=0, column=0, rowspan=3, padx=12, pady=10, sticky="n")
            badge_fr.grid_propagate(False)
            ctk.CTkLabel(badge_fr, text=str(dias),
                         font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
                         text_color="#FFFFFF").pack(pady=(6, 0))
            ctk.CTkLabel(badge_fr, text="dias",
                         font=ctk.CTkFont(FONT_FAMILY, 9),
                         text_color="#FFCDD2").pack()

            # Dados do empréstimo
            ctk.CTkLabel(card, text=loan.book_titulo,
                         font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
                         text_color=TEXT_PRIMARY,
                         anchor="w").grid(row=0, column=1, sticky="w",
                                          padx=0, pady=(10, 2))

            ctk.CTkLabel(card, text=f"👤  {loan.borrower_nome}",
                         font=ctk.CTkFont(FONT_FAMILY, 11),
                         text_color=TEXT_SECONDARY,
                         anchor="w").grid(row=1, column=1, sticky="w")

            parts = []
            if loan.borrower_whatsapp:
                parts.append(f"WhatsApp: {format_phone(loan.borrower_whatsapp)}")
            if loan.borrower_email:
                parts.append(loan.borrower_email)
            ctk.CTkLabel(card,
                         text="  •  ".join(parts) or "Sem contato cadastrado",
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_DISABLED,
                         anchor="w").grid(row=2, column=1, sticky="w", pady=(0, 10))

            # Data prevista
            ctk.CTkLabel(card,
                         text=f"Previsto: {format_date(loan.data_prevista_devolucao)}",
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=WARNING,
                         anchor="e").grid(row=0, column=2, padx=16, sticky="ne",
                                          pady=(10, 0))

        # ── Rodapé ────────────────────────────────────────────────────────────
        GoldSeparator(self).pack(fill="x", pady=(8, 0))
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(footer,
                     text="Entre em contato com os membros para regularizar.",
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=TEXT_SECONDARY).pack(side="left")

        DangerButton(footer, text="Fechar", command=self.destroy,
                     width=90).pack(side="right")
