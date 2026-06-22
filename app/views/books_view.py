"""
Módulo de gestão do acervo de livros (obras e exemplares).
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from datetime import datetime

from app.themes.betel_theme import *
from app.models.book import Book, GENEROS
from app.utils.helpers import show_message, ask_confirm
from app.utils.validators import (validate_required, validate_year)
from app.utils.formatters import truncate
from app.views.widgets import (
    PrimaryButton, SecondaryButton, DangerButton,
    FormEntry, FormTextbox, FormComboBox, SearchEntry,
    TitleLabel, SectionLabel, FieldLabel, GoldSeparator, StyledTable, Toast
)


class BooksView(ctk.CTkFrame):
    def __init__(self, master, book_svc, loan_svc, auth):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.book_svc = book_svc
        self.loan_svc = loan_svc
        self.auth     = auth
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._selected_book_id = None
        self._build()
        self._load_books()

    # ── Layout principal ──────────────────────────────────────────────────────

    def _build(self):
        # Cabeçalho
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))

        TitleLabel(header, text="📚  Acervo").pack(side="left")

        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")
        PrimaryButton(btn_frame, text="＋  Nova Obra", command=self._open_book_form).pack(side="left", padx=4)

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        # Conteúdo dividido em lista + detalhe
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=24, pady=16)
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=2)
        content.grid_rowconfigure(0, weight=1)

        self._build_list_panel(content)
        self._build_detail_panel(content)

    def _build_list_panel(self, parent):
        panel = ctk.CTkFrame(parent, fg_color=BG_MEDIUM, corner_radius=10,
                             border_width=1, border_color=BORDER_COLOR)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        # Barra de busca
        top = ctk.CTkFrame(panel, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=12)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._on_search())
        search = SearchEntry(top, width=260)
        search.configure(textvariable=self.search_var)
        search.pack(side="left")

        self.lbl_count = ctk.CTkLabel(top, text="", font=ctk.CTkFont(FONT_FAMILY, 10),
                                       text_color=TEXT_SECONDARY)
        self.lbl_count.pack(side="right", padx=8)

        # Tabela de obras
        tbl_frame = ctk.CTkFrame(panel, fg_color="transparent")
        tbl_frame.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        tbl_frame.grid_columnconfigure(0, weight=1)
        tbl_frame.grid_rowconfigure(0, weight=1)

        self.table = StyledTable(
            tbl_frame,
            columns=["codigo", "titulo", "autor", "genero", "exemplares"],
            headings=["Código", "Título", "Autor", "Gênero", "Ex."],
            col_widths=[60, 220, 160, 130, 40],
        )
        self.table.pack_with_scrollbar()
        self.table.bind("<<TreeviewSelect>>", self._on_select)
        self.table.bind("<Double-1>", lambda e: self._open_book_form(edit=True))

    def _build_detail_panel(self, parent):
        self.detail_panel = ctk.CTkFrame(parent, fg_color=BG_MEDIUM, corner_radius=10,
                                          border_width=1, border_color=BORDER_COLOR)
        self.detail_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.detail_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self.detail_panel, text="Selecione uma obra",
            text_color=TEXT_SECONDARY,
            font=ctk.CTkFont(FONT_FAMILY, 12)
        ).pack(expand=True)

    def _refresh_detail(self, book_id: int):
        for w in self.detail_panel.winfo_children():
            w.destroy()

        book = self.book_svc.get_book(book_id)
        if not book:
            return
        exemplares = self.book_svc.get_exemplares(book_id)

        scroll = ctk.CTkScrollableFrame(self.detail_panel, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=0, pady=0)
        scroll.grid_columnconfigure(0, weight=1)

        # Título da obra
        ctk.CTkLabel(
            scroll, text=book.titulo,
            font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_PRIMARY, wraplength=260, justify="left"
        ).pack(anchor="w", padx=16, pady=(16, 4))

        ctk.CTkLabel(
            scroll, text=book.autor,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            text_color=GOLD_PRIMARY
        ).pack(anchor="w", padx=16)

        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)

        # Campos de detalhe
        fields = [
            ("Código:", book.codigo),
            ("Editora:", book.editora or "—"),
            ("Ano:", book.ano or "—"),
            ("Gênero:", book.genero_display or "—"),
        ]
        for label, value in fields:
            row = ctk.CTkFrame(scroll, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=2)
            ctk.CTkLabel(row, text=label, font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_SECONDARY, width=70, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=value, font=ctk.CTkFont(FONT_FAMILY, 11),
                         text_color=TEXT_PRIMARY, anchor="w").pack(side="left")

        if book.observacoes:
            tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
            ctk.CTkLabel(scroll, text="Observações:", font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=TEXT_SECONDARY, anchor="w").pack(padx=16, fill="x")
            ctk.CTkLabel(scroll, text=book.observacoes,
                         font=ctk.CTkFont(FONT_FAMILY, 11),
                         text_color=TEXT_PRIMARY, wraplength=260,
                         justify="left", anchor="w").pack(padx=16, pady=(2, 0), fill="x")

        # Exemplares
        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
        ex_header = ctk.CTkFrame(scroll, fg_color="transparent")
        ex_header.pack(fill="x", padx=16)
        ctk.CTkLabel(ex_header, text=f"Exemplares ({len(exemplares)})",
                     font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
                     text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkButton(
            ex_header, text="＋",
            fg_color=GOLD_SUBTLE, hover_color=BG_LIGHT,
            text_color=GOLD_PRIMARY, width=28, height=28,
            corner_radius=6,
            command=lambda: self._add_exemplar(book_id)
        ).pack(side="right")

        for ex in exemplares:
            color = STATUS_COLORS.get(ex.status, TEXT_SECONDARY)
            ex_row = ctk.CTkFrame(scroll, fg_color=BG_LIGHT, corner_radius=6)
            ex_row.pack(fill="x", padx=16, pady=3)

            ctk.CTkLabel(ex_row, text=ex.codigo_exemplar,
                         font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                         text_color=TEXT_PRIMARY).pack(side="left", padx=10, pady=6)
            ctk.CTkLabel(ex_row, text=ex.status,
                         font=ctk.CTkFont(FONT_FAMILY, 10),
                         text_color=color).pack(side="left")

            # Botão baixa (somente master)
            if self.auth.is_master and ex.status not in ("Emprestado", "Baixado"):
                ctk.CTkButton(
                    ex_row, text="Baixar",
                    fg_color="transparent", hover_color=ERROR_BG,
                    text_color=ERROR,
                    font=ctk.CTkFont(FONT_FAMILY, 10),
                    width=52, height=24, corner_radius=4,
                    command=lambda eid=ex.id: self._baixar_exemplar(eid)
                ).pack(side="right", padx=6)

        # Botões de ação da obra
        tk.Frame(scroll, bg=SEPARATOR, height=1).pack(fill="x", padx=16, pady=8)
        btn_fr = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_fr.pack(fill="x", padx=16, pady=(0, 16))

        SecondaryButton(btn_fr, text="✏ Editar", width=100,
                        command=lambda: self._open_book_form(edit=True)).pack(side="left", padx=(0, 6))
        if self.auth.is_master:
            DangerButton(btn_fr, text="🗑 Excluir", width=100,
                         command=lambda: self._delete_book(book_id)).pack(side="left")

    # ── Ações ──────────────────────────────────────────────────────────────────

    def _load_books(self, term: str = ""):
        books = self.book_svc.search_books(term) if term else self.book_svc.get_all_books()
        rows = []
        for b in books:
            exemplares = self.book_svc.get_exemplares(b.id)
            rows.append({
                "codigo":     b.codigo,
                "titulo":     truncate(b.titulo, 38),
                "autor":      truncate(b.autor, 26),
                "genero":     truncate(b.genero_display, 20),
                "exemplares": str(len(exemplares)),
                "_id":        str(b.id),
            })
        self.table.load_rows(rows)
        self.lbl_count.configure(text=f"{len(books)} obra(s)")

    def _on_search(self):
        self._load_books(self.search_var.get().strip())

    def _on_select(self, event=None):
        iid = self.table.selected_id()
        if iid:
            self._selected_book_id = int(iid)
            self._refresh_detail(self._selected_book_id)

    def _open_book_form(self, edit: bool = False):
        book = None
        if edit and self._selected_book_id:
            book = self.book_svc.get_book(self._selected_book_id)
        BookFormDialog(self, self.book_svc, self.auth, book=book,
                       on_save=self._on_book_saved)

    def _on_book_saved(self, message: str):
        self._load_books()
        if self._selected_book_id:
            self._refresh_detail(self._selected_book_id)
        Toast.show(self.winfo_toplevel(), message)

    def _add_exemplar(self, book_id: int):
        ok, msg, _ = self.book_svc.add_exemplar(book_id)
        if ok:
            self._refresh_detail(book_id)
            self._load_books()
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")

    def _baixar_exemplar(self, exemplar_id: int):
        BaixaDialog(self, self.loan_svc, exemplar_id,
                    on_success=lambda: self._refresh_detail(self._selected_book_id))

    def _delete_book(self, book_id: int):
        if not ask_confirm(self, "Excluir Obra",
                           "Tem certeza que deseja excluir esta obra e todos os seus exemplares?"):
            return
        ok, msg = self.book_svc.delete_book(book_id)
        if ok:
            self._selected_book_id = None
            for w in self.detail_panel.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.detail_panel, text="Selecione uma obra",
                         text_color=TEXT_SECONDARY).pack(expand=True)
            self._load_books()
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")


# ── Formulário de obra ────────────────────────────────────────────────────────

class BookFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, book_svc, auth, book=None, on_save=None):
        super().__init__(parent)
        self.book_svc = book_svc
        self.auth     = auth
        self.book     = book
        self.on_save  = on_save

        self.title("Editar Obra" if book else "Nova Obra")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(False, False)
        self.grab_set()

        from app.utils.helpers import center_window
        center_window(self, 520, 640)
        self._build()
        if book:
            self._populate()

    def _build(self):
        ctk.CTkLabel(
            self,
            text="Editar Obra" if self.book else "Cadastrar Nova Obra",
            font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
            text_color=TEXT_PRIMARY
        ).pack(padx=24, pady=(20, 4), anchor="w")

        GoldSeparator(self).pack(fill="x", padx=24, pady=(0, 16))

        form = ctk.CTkScrollableFrame(self, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=0)

        def field(label, widget_factory, row):
            FieldLabel(form, text=label).grid(row=row*2,   column=0, sticky="w", pady=(6, 0))
            w = widget_factory()
            w.grid(          row=row*2+1, column=0, sticky="ew", pady=(2, 0))
            return w

        form.grid_columnconfigure(0, weight=1)

        self.e_titulo   = field("Título *",   lambda: FormEntry(form, width=460), 0)
        self.e_autor    = field("Autor *",    lambda: FormEntry(form, width=460), 1)
        self.e_editora  = field("Editora",    lambda: FormEntry(form, width=460), 2)
        self.e_ano      = field("Ano",        lambda: FormEntry(form, width=460, placeholder="Ex: 2023"), 3)

        # Gênero
        FieldLabel(form, text="Gênero").grid(row=8, column=0, sticky="w", pady=(6, 0))
        self.cb_genero = FormComboBox(form, values=GENEROS, width=460)
        self.cb_genero.grid(row=9, column=0, sticky="ew", pady=(2, 0))
        self.cb_genero.set(GENEROS[0])
        self.cb_genero.configure(command=self._on_genero_change)

        # Tema livre (escondido por padrão)
        self.tema_frame = ctk.CTkFrame(form, fg_color="transparent")
        self.tema_frame.grid(row=10, column=0, sticky="ew")
        FieldLabel(self.tema_frame, text="Informe o tema").pack(anchor="w", pady=(6, 0))
        self.e_tema = FormEntry(self.tema_frame, width=460, placeholder="Descreva o tema")
        self.e_tema.pack(fill="x")
        self.tema_frame.grid_remove()

        self.e_obs = field("Observações",
                           lambda: FormTextbox(form, width=460, height=70), 5)

        # Botões
        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        PrimaryButton(btn_fr, text="Salvar", command=self._save).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy).pack(side="right")

    def _on_genero_change(self, value):
        if value == "Outro Tema":
            self.tema_frame.grid()
        else:
            self.tema_frame.grid_remove()

    def _populate(self):
        b = self.book
        self.e_titulo.set_value(b.titulo)
        self.e_autor.set_value(b.autor)
        self.e_editora.set_value(b.editora)
        self.e_ano.set_value(b.ano)
        self.cb_genero.set(b.genero or GENEROS[0])
        self._on_genero_change(b.genero)
        self.e_tema.set_value(b.tema_livre)
        self.e_obs.set_value(b.observacoes)

    def _save(self):
        titulo   = self.e_titulo.get_value()
        autor    = self.e_autor.get_value()
        editora  = self.e_editora.get_value()
        ano      = self.e_ano.get_value()
        genero   = self.cb_genero.get()
        tema     = self.e_tema.get_value() if genero == "Outro Tema" else ""
        obs      = self.e_obs.get_value()

        # Validações
        for ok, msg in [
            validate_required(titulo, "Título"),
            validate_required(autor,  "Autor"),
            validate_year(ano),
        ]:
            if not ok:
                show_message(self, "Campo inválido", msg, "error")
                return
        if genero == "Outro Tema" and not tema.strip():
            show_message(self, "Campo inválido", "Informe o tema quando 'Outro Tema' for selecionado.", "error")
            return

        # Verificar duplicidade
        dup = self.book_svc.check_duplicate(titulo, autor,
                                            exclude_id=self.book.id if self.book else None)
        if dup and not self.book:
            from app.utils.helpers import ask_yes_no_cancel
            resp = ask_yes_no_cancel(self, "Duplicidade",
                                     "Essa obra já está cadastrada.\nDeseja duplicá-la?")
            if not resp:
                return

        if self.book:
            # Edição
            self.book.titulo    = titulo
            self.book.autor     = autor
            self.book.editora   = editora
            self.book.ano       = ano
            self.book.genero    = genero
            self.book.tema_livre = tema
            self.book.observacoes = obs
            ok, msg = self.book_svc.update_book(self.book)
        else:
            # Criação
            new_book = Book(
                titulo=titulo, autor=autor, editora=editora, ano=ano,
                genero=genero, tema_livre=tema, observacoes=obs
            )
            ok, msg, _ = self.book_svc.create_book(new_book)

        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            show_message(self, "Erro", msg, "error")


# ── Diálogo de baixa ──────────────────────────────────────────────────────────

class BaixaDialog(ctk.CTkToplevel):
    def __init__(self, parent, loan_svc, exemplar_id, on_success=None):
        super().__init__(parent)
        self.loan_svc    = loan_svc
        self.exemplar_id = exemplar_id
        self.on_success  = on_success

        from app.models.baixa import MOTIVOS_BAIXA
        self.MOTIVOS = MOTIVOS_BAIXA

        self.title("Dar Baixa em Exemplar")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(False, False)
        self.grab_set()
        from app.utils.helpers import center_window
        center_window(self, 400, 340)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Baixa de Exemplar",
                     font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
                     text_color=ERROR).pack(padx=24, pady=(20, 4), anchor="w")
        GoldSeparator(self).pack(fill="x", padx=24, pady=(0, 16))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24)

        FieldLabel(body, text="Motivo *").pack(anchor="w")
        self.cb_motivo = FormComboBox(body, values=self.MOTIVOS, width=360)
        self.cb_motivo.pack(fill="x", pady=(4, 12))
        self.cb_motivo.set(self.MOTIVOS[0])

        FieldLabel(body, text="Observação").pack(anchor="w")
        self.e_obs = FormTextbox(body, width=360, height=80)
        self.e_obs.pack(fill="x", pady=(4, 0))

        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        DangerButton(btn_fr, text="Confirmar Baixa", command=self._confirm, width=160).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy, width=100).pack(side="right")

    def _confirm(self):
        motivo = self.cb_motivo.get()
        obs    = self.e_obs.get_value()
        if not ask_confirm(self, "Confirmar Baixa",
                           f"Deseja realmente dar baixa com motivo '{motivo}'?\nEsta ação não pode ser desfeita."):
            return
        ok, msg = self.loan_svc.baixar_exemplar(self.exemplar_id, motivo, obs)
        if ok:
            if self.on_success:
                self.on_success()
            Toast.show(self.winfo_toplevel(), msg)
            self.destroy()
        else:
            show_message(self, "Erro", msg, "error")
