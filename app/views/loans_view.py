"""
Módulo de empréstimos e devoluções.
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk

from app.themes.betel_theme import *
from app.utils.helpers import show_message, ask_confirm
from app.utils.formatters import format_date, truncate
from app.views.widgets import (
    PrimaryButton, SecondaryButton, DangerButton,
    FormComboBox, SearchEntry,
    TitleLabel, SectionLabel, FieldLabel, GoldSeparator, StyledTable, Toast, StatusBadge
)


class LoansView(ctk.CTkFrame):
    def __init__(self, master, loan_svc, book_svc, borr_svc, auth):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.loan_svc = loan_svc
        self.book_svc = book_svc
        self.borr_svc = borr_svc
        self.auth     = auth
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._filter = "ativos"
        self._build()
        self._load()

    def _build(self):
        # Cabeçalho
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        TitleLabel(header, text="🔄  Empréstimos").pack(side="left")
        PrimaryButton(header, text="＋  Novo Empréstimo",
                      command=self._open_loan_form).pack(side="right")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        # Filtros
        filter_fr = ctk.CTkFrame(self, fg_color="transparent")
        filter_fr.grid(row=2, column=0, sticky="ew", padx=24, pady=(12, 0))

        self.seg = ctk.CTkSegmentedButton(
            filter_fr,
            values=["Ativos", "Em Atraso", "Todos"],
            command=self._on_filter,
            fg_color=BG_LIGHT,
            selected_color=GOLD_PRIMARY,
            selected_hover_color=GOLD_HOVER,
            unselected_color=BG_LIGHT,
            unselected_hover_color=BG_MEDIUM,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(FONT_FAMILY, 12)
        )
        self.seg.pack(side="left")
        self.seg.set("Ativos")

        self.lbl_count = ctk.CTkLabel(filter_fr, text="",
                                       font=ctk.CTkFont(FONT_FAMILY, 10),
                                       text_color=TEXT_SECONDARY)
        self.lbl_count.pack(side="right", padx=8, pady=6)

        # Tabela
        tbl_frame = ctk.CTkFrame(self, fg_color=BG_MEDIUM, corner_radius=10,
                                  border_width=1, border_color=BORDER_COLOR)
        tbl_frame.grid(row=3, column=0, sticky="nsew", padx=24, pady=(8, 8))
        tbl_frame.grid_columnconfigure(0, weight=1)
        tbl_frame.grid_rowconfigure(0, weight=1)

        self.table = StyledTable(
            tbl_frame,
            columns=["exemplar", "titulo", "membro", "retirada", "prevista", "status"],
            headings=["Exemplar", "Obra", "Membro", "Retirada", "Devolução Prev.", "Status"],
            col_widths=[90, 220, 160, 90, 110, 90],
        )
        self.table.pack_with_scrollbar()
        self.table.bind("<<TreeviewSelect>>", self._on_select)

        # Painel de ação lateral
        self._selected_loan_id = None
        action_fr = ctk.CTkFrame(self, fg_color="transparent")
        action_fr.grid(row=4, column=0, sticky="ew", padx=24, pady=(0, 16))

        self.btn_devolver = SecondaryButton(
            action_fr, text="✅  Registrar Devolução",
            command=self._devolver, state="disabled", width=200
        )
        self.btn_devolver.pack(side="left", padx=(0, 8))

        self.lbl_selected = ctk.CTkLabel(
            action_fr, text="Selecione um empréstimo",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_DISABLED
        )
        self.lbl_selected.pack(side="left")

    def _load(self):
        if self._filter == "ativos":
            loans = self.loan_svc.get_active_loans()
        elif self._filter == "atraso":
            loans = self.loan_svc.get_overdue_loans()
        else:
            loans = self.loan_svc.get_all_loans()

        rows = []
        for ln in loans:
            tag = "error" if ln.atrasado else ("odd" if len(rows) % 2 else "even")
            status_text = "ATRASADO" if ln.atrasado else ("Ativo" if ln.status == "ativo" else "Devolvido")
            rows.append({
                "exemplar": ln.exemplar_codigo,
                "titulo":   truncate(ln.book_titulo, 36),
                "membro":   truncate(ln.borrower_nome, 26),
                "retirada": format_date(ln.data_retirada),
                "prevista": format_date(ln.data_prevista_devolucao),
                "status":   status_text,
                "_id":      str(ln.id),
                "_tags":    [tag],
            })
        self.table.load_rows(rows)
        self.lbl_count.configure(text=f"{len(loans)} registro(s)")
        self._selected_loan_id = None
        self.btn_devolver.configure(state="disabled")
        self.lbl_selected.configure(text="Selecione um empréstimo")

    def _on_filter(self, value):
        map_ = {"Ativos": "ativos", "Em Atraso": "atraso", "Todos": "todos"}
        self._filter = map_.get(value, "ativos")
        self._load()

    def _on_select(self, event=None):
        iid = self.table.selected_id()
        if not iid:
            return
        self._selected_loan_id = int(iid)
        vals = self.table.selected_values()
        if vals:
            self.lbl_selected.configure(
                text=f"Selecionado: {vals[0]}  —  {vals[1]}",
                text_color=TEXT_PRIMARY
            )
            status = vals[5]
            self.btn_devolver.configure(
                state="normal" if status in ("Ativo", "ATRASADO") else "disabled"
            )

    def _devolver(self):
        if not self._selected_loan_id:
            return
        if not ask_confirm(self, "Devolução",
                           "Confirmar a devolução deste exemplar?"):
            return
        ok, msg = self.loan_svc.devolver(self._selected_loan_id)
        if ok:
            self._load()
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")

    def _open_loan_form(self):
        LoanFormDialog(self, self.loan_svc, self.book_svc, self.borr_svc,
                       on_save=lambda msg: (self._load(),
                                            Toast.show(self.winfo_toplevel(), msg)))


# ── Formulário de novo empréstimo ─────────────────────────────────────────────

class LoanFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, loan_svc, book_svc, borr_svc, on_save=None):
        super().__init__(parent)
        self.loan_svc = loan_svc
        self.book_svc = book_svc
        self.borr_svc = borr_svc
        self.on_save  = on_save

        self._books     = []
        self._borrowers = []
        self._exemplares = []

        self.title("Novo Empréstimo")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(True, True)
        self.grab_set()
        from app.utils.helpers import center_window
        center_window(self, 520, 500)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Registrar Empréstimo",
                     font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(padx=24, pady=(20, 4), anchor="w")
        GoldSeparator(self).pack(fill="x", padx=24, pady=(0, 16))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24)
        body.grid_columnconfigure(0, weight=1)

        # Obra
        FieldLabel(body, text="Obra *").grid(row=0, column=0, sticky="w")
        books = self.book_svc.get_all_books()
        self._books = books
        book_names = [f"[{b.codigo}] {b.titulo}" for b in books]
        self.cb_book = FormComboBox(body, values=book_names, width=460)
        self.cb_book.grid(row=1, column=0, sticky="ew", pady=(4, 12))
        self.cb_book.set("Selecione uma obra...")
        self.cb_book.configure(command=self._on_book_select)

        # Exemplar
        FieldLabel(body, text="Exemplar *").grid(row=2, column=0, sticky="w")
        self.cb_exemplar = FormComboBox(body, values=[], width=460)
        self.cb_exemplar.grid(row=3, column=0, sticky="ew", pady=(4, 12))
        self.cb_exemplar.set("Selecione a obra primeiro...")

        # Membro
        FieldLabel(body, text="Membro *").grid(row=4, column=0, sticky="w")
        borrowers = self.borr_svc.get_all()
        self._borrowers = borrowers
        borr_names = [f"{b.nome}" for b in borrowers]
        self.cb_borrower = FormComboBox(body, values=borr_names, width=460)
        self.cb_borrower.grid(row=5, column=0, sticky="ew", pady=(4, 12))
        self.cb_borrower.set("Selecione o membro...")

        # Info prazo
        from datetime import date, timedelta
        devolucao = (date.today() + timedelta(days=7)).strftime("%d/%m/%Y")
        ctk.CTkLabel(
            body,
            text=f"ℹ  Prazo padrão: 7 dias  |  Devolução prevista: {devolucao}",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY
        ).grid(row=6, column=0, sticky="w", pady=(0, 8))

        # Mensagem de erro/info
        self.lbl_msg = ctk.CTkLabel(body, text="", font=ctk.CTkFont(FONT_FAMILY, 11),
                                    text_color=ERROR, wraplength=440)
        self.lbl_msg.grid(row=7, column=0, sticky="w")

        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        PrimaryButton(btn_fr, text="Registrar", command=self._save, width=140).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy, width=100).pack(side="right")

    def _on_book_select(self, value):
        try:
            idx = [f"[{b.codigo}] {b.titulo}" for b in self._books].index(value)
            book = self._books[idx]
            exemplares = self.book_svc.get_available_exemplares(book.id)
            self._exemplares = exemplares
            if exemplares:
                names = [e.codigo_exemplar for e in exemplares]
                self.cb_exemplar.configure(values=names)
                self.cb_exemplar.set(names[0])
                self.lbl_msg.configure(text="")
            else:
                self.cb_exemplar.configure(values=[])
                self.cb_exemplar.set("Sem exemplares disponíveis")
                self.lbl_msg.configure(text="Não há exemplares disponíveis para esta obra.")
        except (ValueError, IndexError):
            pass

    def _save(self):
        book_val = self.cb_book.get()
        ex_val   = self.cb_exemplar.get()
        borr_val = self.cb_borrower.get()

        if not self._books or book_val.startswith("Selecione"):
            self.lbl_msg.configure(text="Selecione uma obra.")
            return
        if not self._exemplares or ex_val in ("Selecione a obra primeiro...", "Sem exemplares disponíveis"):
            self.lbl_msg.configure(text="Selecione um exemplar disponível.")
            return
        if not self._borrowers or borr_val == "Selecione o membro...":
            self.lbl_msg.configure(text="Selecione um membro.")
            return

        # Identifica IDs
        try:
            ex_idx = [e.codigo_exemplar for e in self._exemplares].index(ex_val)
            exemplar = self._exemplares[ex_idx]
        except ValueError:
            self.lbl_msg.configure(text="Exemplar inválido.")
            return
        try:
            br_idx = [b.nome for b in self._borrowers].index(borr_val)
            borrower = self._borrowers[br_idx]
        except ValueError:
            self.lbl_msg.configure(text="Membro inválido.")
            return

        ok, msg, _ = self.loan_svc.emprestar(exemplar.id, borrower.id)
        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            self.lbl_msg.configure(text=msg, text_color=ERROR)
