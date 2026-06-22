"""Módulo de gestão de membros da biblioteca."""
import tkinter as tk
import customtkinter as ctk
from datetime import date

from app.themes.betel_theme import *
from app.models.borrower import Borrower
from app.utils.helpers import show_message, ask_confirm
from app.utils.validators import validate_required, validate_email, validate_phone
from app.utils.formatters import format_date, format_phone, truncate
from app.views.widgets import (
    PrimaryButton, SecondaryButton, DangerButton,
    FormEntry, SearchEntry,
    TitleLabel, FieldLabel, GoldSeparator, StyledTable, Toast
)


class BorrowersView(ctk.CTkFrame):
    def __init__(self, master, borr_svc, loan_svc, auth):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.borr_svc = borr_svc
        self.loan_svc = loan_svc
        self.auth     = auth
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._selected_id = None
        self._build()
        self._load()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        TitleLabel(header, text="👥  Membros").pack(side="left")
        PrimaryButton(header, text="＋  Novo Membro",
                      command=self._open_form).pack(side="right")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=16)
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        self._build_list(content)
        self._build_detail(content)

    def _build_list(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=BG_MEDIUM, corner_radius=10,
                             border_width=1, border_color=BORDER_COLOR)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(panel, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=12)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._on_search())
        search = SearchEntry(top, width=260)
        search.configure(textvariable=self.search_var)
        search.pack(side="left")

        self.lbl_count = ctk.CTkLabel(top, text="",
                                       font=ctk.CTkFont(FONT_FAMILY, 10),
                                       text_color=TEXT_SECONDARY)
        self.lbl_count.pack(side="right", padx=8)

        tbl_fr = ctk.CTkFrame(panel, fg_color="transparent")
        tbl_fr.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        tbl_fr.grid_columnconfigure(0, weight=1)
        tbl_fr.grid_rowconfigure(0, weight=1)

        self.table = StyledTable(
            tbl_fr,
            columns=["nome", "whatsapp", "email", "cadastro", "emprestimo"],
            headings=["Nome", "WhatsApp", "E-mail", "Cadastro", "Empréstimo"],
            col_widths=[180, 110, 170, 90, 90],
        )
        self.table.pack_with_scrollbar()
        self.table.bind("<<TreeviewSelect>>", self._on_select)
        self.table.bind("<Double-1>", lambda e: self._open_form(edit=True))

    def _build_detail(self, parent):
        self.detail_panel = ctk.CTkFrame(parent, fg_color=BG_MEDIUM, corner_radius=10,
                                          border_width=1, border_color=BORDER_COLOR)
        self.detail_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(self.detail_panel, text="Selecione um membro",
                     text_color=TEXT_SECONDARY,
                     font=ctk.CTkFont(FONT_FAMILY, 12)).pack(expand=True)

    def _refresh_detail(self, borrower_id: int):
        for w in self.detail_panel.winfo_children():
            w.destroy()

        b = self.borr_svc.get(borrower_id)
        if not b:
            return
        loan = self.loan_svc.get_active_by_borrower(borrower_id)

        scroll = ctk.CTkScrollableFrame(self.detail_panel, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        ctk.CTkLabel(scroll, text=b.nome,
                     font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
                     text_color=TEXT_PRIMARY,
                     wraplength=240, justify="left").pack(anchor="w", padx=16, pady=(16, 4))

        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)

        fields = [
            ("E-mail:",    b.email or "—"),
            ("WhatsApp:",  format_phone(b.whatsapp) or "—"),
            ("Telefone:",  format_phone(b.telefone) or "—"),
            ("Cadastrado:", format_date(b.data_cadastro)),
        ]
        for label, value in fields:
            row = ctk.CTkFrame(scroll, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=2)
            ctk.CTkLabel(row, text=label,
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_SECONDARY, width=80, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value,
                         font=ctk.CTkFont(FONT_FAMILY, 11),
                         text_color=TEXT_PRIMARY, anchor="w").pack(side="left")

        # Empréstimo ativo
        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
        ctk.CTkLabel(scroll, text="Empréstimo Ativo",
                     font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", padx=16)

        if loan:
            card_color = ERROR_BG if loan.atrasado else WARNING_BG
            card = ctk.CTkFrame(scroll, fg_color=card_color, corner_radius=8)
            card.pack(fill="x", padx=16, pady=6)
            ctk.CTkLabel(card, text=loan.book_titulo,
                         font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                         text_color=WARNING,
                         wraplength=220, justify="left").pack(anchor="w", padx=12, pady=(8, 2))
            ctk.CTkLabel(card, text=f"Exemplar: {loan.exemplar_codigo}",
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_SECONDARY).pack(anchor="w", padx=12)
            color = ERROR if loan.atrasado else TEXT_SECONDARY
            ctk.CTkLabel(card,
                         text=f"Devolução: {format_date(loan.data_prevista_devolucao)}" +
                              ("  ⚠ ATRASADO" if loan.atrasado else ""),
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=color).pack(anchor="w", padx=12, pady=(0, 6))

            # Botão de devolução diretamente no painel do membro
            ctk.CTkButton(
                card,
                text="✅  Registrar Devolução",
                fg_color=SUCCESS_BG,
                hover_color="#1E4A20",
                text_color=SUCCESS,
                font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                height=32,
                corner_radius=6,
                border_width=0,
                command=lambda ln=loan, bid=borrower_id: self._devolver_do_membro(ln, bid)
            ).pack(fill="x", padx=12, pady=(0, 10))
        else:
            ctk.CTkLabel(scroll, text="Nenhum empréstimo ativo.",
                         font=ctk.CTkFont(FONT_FAMILY, 11),
                         text_color=TEXT_SECONDARY).pack(anchor="w", padx=16, pady=4)

        # Histórico de empréstimos
        history = self.loan_svc.get_history_by_borrower(borrower_id)
        if len(history) > 1 or (len(history) == 1 and history[0].status == "devolvido"):
            tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
            ctk.CTkLabel(scroll, text=f"Histórico ({len(history)} empréstimos)",
                         font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_PRIMARY).pack(anchor="w", padx=16)
            for h in history[:5]:
                if h.status == "devolvido":
                    row = ctk.CTkFrame(scroll, fg_color="transparent")
                    row.pack(fill="x", padx=16, pady=2)
                    ctk.CTkLabel(row, text=f"✓ {truncate(h.book_titulo, 28)}",
                                 font=ctk.CTkFont(FONT_FAMILY, 10),
                                 text_color=TEXT_SECONDARY).pack(side="left")
                    ctk.CTkLabel(row, text=format_date(h.data_devolucao),
                                 font=ctk.CTkFont(FONT_FAMILY, 10),
                                 text_color=TEXT_DISABLED).pack(side="right")

        # Botões
        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
        btn_fr = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_fr.pack(fill="x", padx=16, pady=(0, 16))
        SecondaryButton(btn_fr, text="✏ Editar", width=100,
                        command=lambda: self._open_form(edit=True)).pack(side="left", padx=(0, 6))
        DangerButton(btn_fr, text="Desativar", width=100,
                     command=lambda: self._deactivate(borrower_id)).pack(side="left")

    def _load(self, term: str = ""):
        borrowers = self.borr_svc.search(term) if term else self.borr_svc.get_all()
        rows = []
        for b in borrowers:
            loan = self.loan_svc.get_active_by_borrower(b.id)
            emp_text = f"📖 {truncate(loan.book_titulo, 15)}" if loan else "—"
            tag = "warning" if (loan and loan.atrasado) else ("even" if len(rows) % 2 == 0 else "odd")
            rows.append({
                "nome":       truncate(b.nome, 28),
                "whatsapp":   format_phone(b.whatsapp) or "—",
                "email":      truncate(b.email, 26) or "—",
                "cadastro":   format_date(b.data_cadastro),
                "emprestimo": emp_text,
                "_id":        str(b.id),
                "_tags":      [tag],
            })
        self.table.load_rows(rows)
        self.lbl_count.configure(text=f"{len(borrowers)} membro(s)")

    def _on_search(self):
        self._load(self.search_var.get().strip())

    def _on_select(self, event=None):
        iid = self.table.selected_id()
        if iid:
            self._selected_id = int(iid)
            self._refresh_detail(self._selected_id)

    def _devolver_do_membro(self, loan, borrower_id: int):
        """Registra a devolução a partir do painel de detalhes do membro."""
        if not ask_confirm(self, "Devolução",
                           f"Confirmar devolução de '{loan.book_titulo}'?"):
            return
        ok, msg = self.loan_svc.devolver(loan.id)
        if ok:
            self._load()
            self._refresh_detail(borrower_id)
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")

    def _open_form(self, edit: bool = False):
        b = self.borr_svc.get(self._selected_id) if edit and self._selected_id else None
        BorrowerFormDialog(self, self.borr_svc, borrower=b,
                           on_save=lambda msg: (self._load(), self._refresh_detail(self._selected_id) if self._selected_id else None, Toast.show(self.winfo_toplevel(), msg)))

    def _deactivate(self, borrower_id: int):
        loan = self.loan_svc.get_active_by_borrower(borrower_id)
        if loan:
            show_message(self, "Ação bloqueada",
                         "Este membro possui um empréstimo ativo. Registre a devolução primeiro.", "warning")
            return
        if not ask_confirm(self, "Desativar Membro", "Deseja desativar este membro?"):
            return
        ok, msg = self.borr_svc.deactivate(borrower_id)
        if ok:
            self._selected_id = None
            for w in self.detail_panel.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.detail_panel, text="Selecione um membro",
                         text_color=TEXT_SECONDARY).pack(expand=True)
            self._load()
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")


# ── Formulário de membro ──────────────────────────────────────────────────────

class BorrowerFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, borr_svc, borrower=None, on_save=None):
        super().__init__(parent)
        self.borr_svc = borr_svc
        self.borrower = borrower
        self.on_save  = on_save

        self.title("Editar Membro" if borrower else "Novo Membro")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(True, True)
        self.grab_set()
        from app.utils.helpers import center_window
        center_window(self, 480, 460)
        self._build()
        if borrower:
            self._populate()

    def _build(self):
        ctk.CTkLabel(self,
                     text="Editar Membro" if self.borrower else "Cadastrar Membro",
                     font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(padx=24, pady=(20, 4), anchor="w")
        GoldSeparator(self).pack(fill="x", padx=24, pady=(0, 16))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24)
        body.grid_columnconfigure(0, weight=1)

        def field(row, label, entry):
            FieldLabel(body, text=label).grid(row=row*2, column=0, sticky="w", pady=(6, 0))
            entry.grid(row=row*2+1, column=0, sticky="ew", pady=(2, 0))
            return entry

        self.e_nome     = field(0, "Nome Completo *",  FormEntry(body, width=420))
        self.e_email    = field(1, "E-mail",           FormEntry(body, width=420))
        self.e_whatsapp = field(2, "WhatsApp",         FormEntry(body, width=420, placeholder="(DDD) 9XXXX-XXXX"))
        self.e_telefone = field(3, "Telefone",         FormEntry(body, width=420, placeholder="(DDD) XXXX-XXXX"))

        self.lbl_msg = ctk.CTkLabel(body, text="",
                                    font=ctk.CTkFont(FONT_FAMILY, 11),
                                    text_color=ERROR, wraplength=420)
        self.lbl_msg.grid(row=9, column=0, sticky="w", pady=(8, 0))

        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        PrimaryButton(btn_fr, text="Salvar", command=self._save).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy).pack(side="right")

    def _populate(self):
        b = self.borrower
        self.e_nome.set_value(b.nome)
        self.e_email.set_value(b.email)
        self.e_whatsapp.set_value(b.whatsapp)
        self.e_telefone.set_value(b.telefone)

    def _save(self):
        nome     = self.e_nome.get_value()
        email    = self.e_email.get_value()
        whatsapp = self.e_whatsapp.get_value()
        telefone = self.e_telefone.get_value()

        for ok, msg in [
            validate_required(nome, "Nome Completo"),
            validate_email(email),
            validate_phone(whatsapp, "WhatsApp"),
            validate_phone(telefone, "Telefone"),
        ]:
            if not ok:
                self.lbl_msg.configure(text=msg)
                return

        if self.borrower:
            self.borrower.nome     = nome
            self.borrower.email    = email
            self.borrower.whatsapp = whatsapp
            self.borrower.telefone = telefone
            ok, msg = self.borr_svc.update(self.borrower)
        else:
            b = Borrower(nome=nome, email=email, whatsapp=whatsapp,
                         telefone=telefone, data_cadastro=date.today())
            ok, msg, _ = self.borr_svc.create(b)

        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            self.lbl_msg.configure(text=msg)
