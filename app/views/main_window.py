"""Janela principal da aplicação com sidebar de navegação."""
import tkinter as tk
from pathlib import Path
import customtkinter as ctk
from PIL import Image

from app.themes.betel_theme import *
from app.utils.helpers import ask_confirm, get_app_icon_path
from app.views.widgets import Toast


IMG_DIR = Path(__file__).parent.parent.parent / "IMG"

_DEV_NAME    = "Farah Tecnology"
_DEV_CONTACT = "(21) 99393-6450"


class MainWindow(ctk.CTk):
    """Janela principal: sidebar esquerda + área de conteúdo."""

    def __init__(self, auth_service, book_service, borrower_service,
                 loan_service, backup_service):
        super().__init__()
        self.auth     = auth_service
        self.book_svc = book_service
        self.borr_svc = borrower_service
        self.loan_svc = loan_service
        self.back_svc = backup_service

        self.title("Biblioteca Betel — Sistema de Gestão de Acervo")
        self.configure(fg_color=BG_DARK)
        self.minsize(1000, 650)
        self.after(10, lambda: self.state("zoomed"))

        # Ícone da barra de tarefas
        ico = get_app_icon_path()
        if ico:
            self.after(150, lambda: self.iconbitmap(ico))

        self._current_view = None
        self._nav_buttons  = {}
        self._build()
        self._check_overdue_on_start()
        self.navigate("dashboard")

        self.bind("<Control-h>", lambda e: self.navigate("dashboard"))
        self.bind("<Control-l>", lambda e: self.navigate("loans"))
        self.bind("<Control-b>", lambda e: self.navigate("books"))
        self.bind("<Control-m>", lambda e: self.navigate("borrowers"))
        self.bind("<Control-f>", lambda e: self.navigate("search"))

    # ── Layout ────────────────────────────────────────────────────────────────

    def _build(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_content_area()

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self, width=SIDEBAR_WIDTH, corner_radius=0,
            fg_color=BG_SIDEBAR, border_width=0
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)

        # ── Logo + nome (linha compacta sem bordas extras) ─────────────────────
        logo_frame = ctk.CTkFrame(sidebar, fg_color="transparent", border_width=0)
        logo_frame.grid(row=0, column=0, pady=(20, 4), padx=16, sticky="ew")

        logo_path = IMG_DIR / "Logo 1 da igreja.png"
        if logo_path.exists():
            img_small = Image.open(logo_path).resize((26, 26), Image.LANCZOS)
            ctk_small  = ctk.CTkImage(light_image=img_small, dark_image=img_small, size=(26, 26))
            ctk.CTkLabel(logo_frame, image=ctk_small, text="",
                         fg_color="transparent").pack(side="left", padx=(0, 8))

        name_fr = ctk.CTkFrame(logo_frame, fg_color="transparent", border_width=0)
        name_fr.pack(side="left")
        ctk.CTkLabel(name_fr, text="Biblioteca",
                     font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
                     text_color=GOLD_PRIMARY).pack(anchor="w")
        ctk.CTkLabel(name_fr, text="Betel",
                     font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w")

        tk.Frame(sidebar, bg=GOLD_PRIMARY, height=1).grid(
            row=1, column=0, sticky="ew", padx=16, pady=(8, 4)
        )

        # ── Navegação principal ────────────────────────────────────────────────
        nav_items = [
            ("dashboard", "🏠  Dashboard",   "Ctrl+H"),
            ("books",     "📚  Acervo",       "Ctrl+B"),
            ("loans",     "🔄  Empréstimos",  "Ctrl+L"),
            ("borrowers", "👥  Membros",       "Ctrl+M"),
            ("search",    "🔍  Busca Global", "Ctrl+F"),
        ]
        for i, (key, label, _) in enumerate(nav_items, start=2):
            btn = self._make_nav_btn(sidebar, key, label)
            btn.grid(row=i, column=0, padx=8, pady=2, sticky="ew")
            self._nav_buttons[key] = btn

        # Ajuda logo abaixo dos itens de navegação
        btn_help = self._make_nav_btn(sidebar, "help", "❓  Ajuda")
        btn_help.grid(row=7, column=0, padx=8, pady=2, sticky="ew")
        btn_help.configure(command=self._open_help)

        tk.Frame(sidebar, bg=SEPARATOR, height=1).grid(
            row=8, column=0, sticky="ew", padx=16, pady=6
        )

        # ── Ferramentas ───────────────────────────────────────────────────────
        tools_items = [
            ("backup", "💾  Backup"),
            ("admin",  "⚙  Administração"),
        ]
        for i, (key, label) in enumerate(tools_items, start=9):
            if key == "admin" and not self.auth.is_master:
                continue
            btn = self._make_nav_btn(sidebar, key, label)
            btn.grid(row=i, column=0, padx=8, pady=2, sticky="ew")
            self._nav_buttons[key] = btn

        # Spacer
        sidebar.grid_rowconfigure(11, weight=1)

        # ── Usuário logado ─────────────────────────────────────────────────────
        user_frame = ctk.CTkFrame(sidebar, fg_color=BG_LIGHT, corner_radius=8,
                                  border_width=0)
        user_frame.grid(row=12, column=0, padx=10, pady=(0, 4), sticky="ew")
        user_frame.grid_columnconfigure(0, weight=1)

        user = self.auth.current_user
        role_color = GOLD_PRIMARY if user.role == "ADMIN_MASTER" else "#4FC3F7"

        ctk.CTkLabel(
            user_frame,
            text=f"  {user.full_name}",
            font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w"
        ).grid(row=0, column=0, padx=(6, 8), pady=(10, 2), sticky="ew")

        ctk.CTkLabel(
            user_frame,
            text=f"  {user.role_display}",
            font=ctk.CTkFont(FONT_FAMILY, 10),
            text_color=role_color,
            anchor="w"
        ).grid(row=1, column=0, padx=(6, 8), sticky="ew")

        tk.Frame(user_frame, bg=SEPARATOR, height=1).grid(
            row=2, column=0, sticky="ew", padx=8, pady=(6, 0)
        )

        ctk.CTkButton(
            user_frame,
            text="⏻  Sair do Sistema",
            fg_color=ERROR_BG,
            hover_color="#5A1E1E",
            text_color=ERROR,
            font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
            height=34,
            corner_radius=6,
            border_width=0,
            command=self._logout
        ).grid(row=3, column=0, padx=8, pady=(4, 10), sticky="ew")

        # ── Crédito do desenvolvedor ───────────────────────────────────────────
        dev_frame = ctk.CTkFrame(sidebar, fg_color="transparent", border_width=0)
        dev_frame.grid(row=13, column=0, padx=10, pady=(0, 10), sticky="ew")

        ctk.CTkLabel(
            dev_frame,
            text=f"{_DEV_NAME}  •  {_DEV_CONTACT}",
            font=ctk.CTkFont(FONT_FAMILY, 9),
            text_color=TEXT_DISABLED,
            anchor="center"
        ).pack(fill="x")

    def _make_nav_btn(self, parent, key, label):
        return ctk.CTkButton(
            parent,
            text=f"  {label}",
            anchor="w",
            fg_color="transparent",
            hover_color=BG_LIGHT,
            text_color=TEXT_SECONDARY,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            height=38,
            corner_radius=6,
            border_width=0,
            command=lambda k=key: self.navigate(k)
        )

    def _build_content_area(self):
        self.content_frame = ctk.CTkFrame(self, fg_color=BG_DARK,
                                          corner_radius=0, border_width=0)
        self.content_frame.grid(row=0, column=1, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

    # ── Navegação ─────────────────────────────────────────────────────────────

    def navigate(self, section: str):
        for key, btn in self._nav_buttons.items():
            if key == section:
                btn.configure(fg_color=GOLD_SUBTLE, text_color=GOLD_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)

        if self._current_view:
            self._current_view.destroy()
            self._current_view = None

        view = self._create_view(section)
        if view:
            self._current_view = view
            view.grid(row=0, column=0, sticky="nsew")

    def _create_view(self, section: str):
        from app.views.dashboard_view  import DashboardView
        from app.views.books_view      import BooksView
        from app.views.loans_view      import LoansView
        from app.views.borrowers_view  import BorrowersView
        from app.views.search_view     import SearchView
        from app.views.backup_view     import BackupView
        from app.views.admin_view      import AdminView

        views = {
            "dashboard": lambda: DashboardView(
                self.content_frame, self.book_svc, self.loan_svc,
                self.borr_svc, navigate_callback=self.navigate
            ),
            "books":     lambda: BooksView(
                self.content_frame, self.book_svc, self.loan_svc, self.auth
            ),
            "loans":     lambda: LoansView(
                self.content_frame, self.loan_svc, self.book_svc,
                self.borr_svc, self.auth
            ),
            "borrowers": lambda: BorrowersView(
                self.content_frame, self.borr_svc, self.loan_svc, self.auth
            ),
            "search":    lambda: SearchView(
                self.content_frame, self.book_svc, self.loan_svc
            ),
            "backup":    lambda: BackupView(self.content_frame, self.back_svc),
            "admin":     lambda: AdminView(self.content_frame, self.auth),
        }
        factory = views.get(section)
        return factory() if factory else None

    # ── Ações ─────────────────────────────────────────────────────────────────

    def _logout(self):
        if ask_confirm(self, "Sair", "Deseja realmente sair do sistema?"):
            self.auth.logout()
            self.destroy()

    def _check_overdue_on_start(self):
        overdue = self.loan_svc.get_overdue_loans()
        if overdue:
            self.after(900, lambda: self._show_overdue_alert(overdue))

    def _show_overdue_alert(self, overdue_loans):
        from app.views.overdue_alert_view import OverdueAlertView
        OverdueAlertView(self, overdue_loans)

    def show_toast(self, message: str, kind: str = "success"):
        Toast.show(self, message, kind)

    def _open_help(self):
        HelpDialog(self)


# ── Diálogo de ajuda ──────────────────────────────────────────────────────────

class HelpDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Ajuda — Biblioteca Betel")
        self.configure(fg_color=BG_DARK)
        self.resizable(True, True)
        self.grab_set()

        from app.utils.helpers import center_window
        center_window(self, 620, 600)

        ico = get_app_icon_path()
        if ico:
            self.after(150, lambda: self.iconbitmap(ico))

        self._build()

    def _build(self):
        # Cabeçalho
        header = ctk.CTkFrame(self, fg_color=BG_SIDEBAR, corner_radius=0,
                               border_width=0)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text="❓  Como usar o Biblioteca Betel",
            font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
            text_color=GOLD_PRIMARY
        ).pack(padx=24, pady=16, anchor="w")

        # Conteúdo com scroll
        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_DARK, border_width=0)
        scroll.pack(fill="both", expand=True, padx=0, pady=0)
        scroll.grid_columnconfigure(0, weight=1)

        sections = [
            ("🏠  Dashboard", [
                "Visão geral do acervo: total de obras, exemplares disponíveis, empréstimos ativos e membros.",
                "Gráficos de empréstimos recentes e situação do acervo são atualizados automaticamente.",
            ]),
            ("📚  Acervo", [
                "Clique em '＋ Nova Obra' para cadastrar um livro. O primeiro exemplar é criado automaticamente.",
                "Selecione uma obra na lista para ver detalhes, exemplares e botões de edição.",
                "Para adicionar mais exemplares clique em '＋' na seção de exemplares do painel lateral.",
                "Apenas Admin Master pode excluir obras ou dar baixa em exemplares.",
                "O código de cada exemplar (ex: L001-01) é permanente e não muda com empréstimos.",
            ]),
            ("🔄  Empréstimos", [
                "Clique em '＋ Novo Empréstimo', selecione a obra, o exemplar disponível e o membro.",
                "O prazo padrão é de 7 dias. Empréstimos em atraso aparecem destacados em vermelho.",
                "Para registrar a devolução: selecione o empréstimo na lista e clique em '✅ Registrar Devolução'.",
                "Ao abrir o sistema, empréstimos em atraso são alertados automaticamente.",
            ]),
            ("👥  Membros", [
                "Cadastre membros com nome, e-mail, WhatsApp e telefone.",
                "Clique em um membro para ver seus dados e o empréstimo ativo.",
                "É possível registrar a devolução diretamente pelo painel do membro.",
                "Um membro com empréstimo ativo não pode ser desativado.",
            ]),
            ("🔍  Busca Global", [
                "Pesquise por título, autor, código de exemplar ou nome de membro em um único campo.",
                "Os resultados são exibidos separados por categoria em tempo real.",
            ]),
            ("💾  Backup", [
                "Clique em 'Gerar Backup' para salvar uma cópia do banco de dados na pasta 'backups/'.",
                "Os arquivos de backup têm data e hora no nome. Guarde-os em local seguro.",
                "Para restaurar: feche o sistema, substitua o arquivo 'database/biblioteca.db' pelo backup desejado.",
            ]),
            ("⚙  Administração", [
                "Disponível apenas para Admin Master.",
                "Crie novos administradores com perfil Admin ou Admin Master.",
                "Altere senhas de qualquer administrador e consulte os logs de auditoria do sistema.",
            ]),
            ("🔑  Recuperação de Senha", [
                "Na tela de login, clique em 'Esqueci minha senha'.",
                "Usuários Admin: solicite ao Admin Master que redefina sua senha em Administração.",
                "Admin Master: use a Chave de Recuperação salva em 'database/recovery_key.txt'.",
                "Guarde essa chave em local seguro — ela é gerada uma única vez na primeira execução.",
            ]),
        ]

        for title, items in sections:
            # Título da seção
            sec_frame = ctk.CTkFrame(scroll, fg_color=BG_MEDIUM, corner_radius=10,
                                     border_width=0)
            sec_frame.pack(fill="x", padx=20, pady=(12, 0))

            ctk.CTkLabel(
                sec_frame, text=title,
                font=ctk.CTkFont(FONT_FAMILY, 13, "bold"),
                text_color=GOLD_PRIMARY
            ).pack(anchor="w", padx=16, pady=(12, 4))

            for item in items:
                row = ctk.CTkFrame(sec_frame, fg_color="transparent", border_width=0)
                row.pack(fill="x", padx=16, pady=2)
                ctk.CTkLabel(row, text="•", text_color=GOLD_PRIMARY,
                             font=ctk.CTkFont(FONT_FAMILY, 11),
                             width=14).pack(side="left", anchor="nw", pady=1)
                ctk.CTkLabel(row, text=item,
                             font=ctk.CTkFont(FONT_FAMILY, 11),
                             text_color=TEXT_SECONDARY,
                             wraplength=520, justify="left",
                             anchor="w").pack(side="left", fill="x", expand=True)

            ctk.CTkFrame(sec_frame, fg_color="transparent",
                         border_width=0, height=8).pack()

        # Rodapé com crédito
        footer = ctk.CTkFrame(scroll, fg_color=BG_MEDIUM, corner_radius=10,
                               border_width=0)
        footer.pack(fill="x", padx=20, pady=(16, 20))
        ctk.CTkLabel(
            footer,
            text=f"Desenvolvido por  {_DEV_NAME}",
            font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
            text_color=GOLD_PRIMARY
        ).pack(pady=(14, 2))
        ctk.CTkLabel(
            footer,
            text=f"Suporte: {_DEV_CONTACT}",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY
        ).pack(pady=(0, 14))

        # Botão fechar
        btn_fr = ctk.CTkFrame(self, fg_color="transparent", border_width=0)
        btn_fr.pack(fill="x", padx=24, pady=12)
        ctk.CTkButton(
            btn_fr, text="Fechar",
            fg_color=BG_LIGHT, hover_color=BG_MEDIUM,
            text_color=TEXT_SECONDARY, border_width=0,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            height=36, corner_radius=CORNER_RADIUS,
            command=self.destroy
        ).pack(side="right")
