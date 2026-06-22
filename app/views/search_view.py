"""Busca global de obras e exemplares."""
import tkinter as tk
import customtkinter as ctk

from app.themes.betel_theme import *
from app.utils.formatters import truncate, format_date
from app.views.widgets import (
    SearchEntry, TitleLabel, FieldLabel, GoldSeparator, StyledTable
)


class SearchView(ctk.CTkFrame):
    def __init__(self, master, book_svc, loan_svc):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.book_svc = book_svc
        self.loan_svc = loan_svc
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        TitleLabel(header, text="🔍  Busca Global").pack(side="left")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        # Campo de busca proeminente
        search_fr = ctk.CTkFrame(self, fg_color="transparent")
        search_fr.grid(row=2, column=0, sticky="ew", padx=24, pady=(16, 0))

        self.entry = SearchEntry(search_fr, placeholder="🔍  Pesquise por título, autor, editora, código ou gênero...", width=700)
        self.entry.pack(side="left")
        self.entry.bind("<KeyRelease>", lambda e: self._search())

        self.lbl_count = ctk.CTkLabel(search_fr, text="",
                                       font=ctk.CTkFont(FONT_FAMILY, 10),
                                       text_color=TEXT_SECONDARY)
        self.lbl_count.pack(side="left", padx=12)

        # Resultados
        result_fr = ctk.CTkFrame(self, fg_color=BG_MEDIUM, corner_radius=10,
                                  border_width=1, border_color=BORDER_COLOR)
        result_fr.grid(row=3, column=0, sticky="nsew", padx=24, pady=(8, 16))
        result_fr.grid_columnconfigure(0, weight=1)
        result_fr.grid_rowconfigure(0, weight=1)

        self.table = StyledTable(
            result_fr,
            columns=["codigo", "titulo", "autor", "editora", "genero", "exemplar", "status", "membro", "devolucao"],
            headings=["Código", "Título", "Autor", "Editora", "Gênero", "Exemplar", "Status", "Membro", "Devolução Prev."],
            col_widths=[70, 200, 150, 120, 120, 90, 90, 150, 110],
        )
        self.table.pack_with_scrollbar()

        self.entry.focus()

    def _search(self):
        term = self.entry.get().strip()
        if len(term) < 2:
            self.table.load_rows([])
            self.lbl_count.configure(text="")
            return

        books = self.book_svc.search_books(term)
        active_loans = {l.exemplar_id: l for l in self.loan_svc.get_active_loans()}

        rows = []
        for book in books:
            exemplares = self.book_svc.get_exemplares(book.id)
            if not exemplares:
                rows.append(self._make_row(book, None, None, len(rows)))
            else:
                for ex in exemplares:
                    loan = active_loans.get(ex.id)
                    rows.append(self._make_row(book, ex, loan, len(rows)))

        self.table.load_rows(rows)
        self.lbl_count.configure(text=f"{len(rows)} resultado(s)")

    def _make_row(self, book, exemplar, loan, idx) -> dict:
        if exemplar:
            status = exemplar.status
            tag = {
                "Disponível": "success" if idx % 2 == 0 else "success",
                "Emprestado": "warning",
                "Danificado": "error",
                "Perdido":    "error",
                "Baixado":    "odd",
            }.get(status, "even" if idx % 2 == 0 else "odd")
            ex_codigo = exemplar.codigo_exemplar
            membro    = loan.borrower_nome if loan else "—"
            devolucao = format_date(loan.data_prevista_devolucao) if loan else "—"
            if loan and loan.atrasado:
                devolucao += " ⚠"
        else:
            status    = "—"
            ex_codigo = "—"
            membro    = "—"
            devolucao = "—"
            tag       = "even" if idx % 2 == 0 else "odd"

        return {
            "codigo":    book.codigo,
            "titulo":    truncate(book.titulo, 34),
            "autor":     truncate(book.autor, 24),
            "editora":   truncate(book.editora, 18),
            "genero":    truncate(book.genero_display, 18),
            "exemplar":  ex_codigo,
            "status":    status,
            "membro":    truncate(membro, 24),
            "devolucao": devolucao,
            "_tags":     [tag],
        }
