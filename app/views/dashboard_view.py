"""Dashboard principal com estatísticas e gráficos."""
import tkinter as tk
from datetime import datetime
import customtkinter as ctk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from app.themes.betel_theme import *
from app.views.widgets import GoldSeparator

_DIAS_PT = {
    "Monday": "Segunda-feira", "Tuesday": "Terça-feira",
    "Wednesday": "Quarta-feira", "Thursday": "Quinta-feira",
    "Friday": "Sexta-feira", "Saturday": "Sábado", "Sunday": "Domingo",
}
_MESES_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, book_svc, loan_svc, borr_svc, navigate_callback=None):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.book_svc = book_svc
        self.loan_svc = loan_svc
        self.borr_svc = borr_svc
        self.navigate = navigate_callback

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)   # somente o scroll expande
        self._build()

    # ── Build principal ───────────────────────────────────────────────────────

    def _build(self):
        now   = datetime.now()
        dia   = _DIAS_PT.get(now.strftime("%A"), now.strftime("%A"))
        mes   = _MESES_PT.get(now.month, "")
        dstr  = f"{dia}, {now.day} de {mes} de {now.year}"

        # Header
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=28, pady=(18, 0))
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(hdr, text="Dashboard",
                     font=ctk.CTkFont(FONT_FAMILY, 22, "bold"),
                     text_color=TEXT_PRIMARY).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(hdr, text=dstr,
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=TEXT_SECONDARY).grid(row=0, column=1, sticky="e")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=28, pady=(10, 0))

        # Scroll principal
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        scroll.grid(row=2, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        # Dados
        stats   = self.book_svc.get_stats()
        overdue = self.loan_svc.count_overdue()
        members = self.borr_svc.count()

        self._build_cards(scroll, stats, overdue, members)
        self._build_main_panels(scroll, stats)

    # ── Cards de KPI ─────────────────────────────────────────────────────────

    def _build_cards(self, parent, stats, overdue, members):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=20, pady=(20, 0))
        for c in range(6):
            grid.grid_columnconfigure(c, weight=1)

        data = [
            ("📚", "Total de Obras",      stats["total_obras"],      GOLD_PRIMARY),
            ("📖", "Exemplares",          stats["total_exemplares"], "#4FC3F7"),
            ("✅", "Disponíveis",         stats["disponiveis"],      SUCCESS),
            ("🔄", "Emprestados",         stats["emprestados"],      WARNING),
            ("⚠️", "Em Atraso",          overdue,                   ERROR),
            ("👥", "Membros",             members,                   "#AB47BC"),
        ]
        for col, (icon, label, val, color) in enumerate(data):
            self._kpi_card(grid, icon, label, str(val), color).grid(
                row=0, column=col, padx=5, sticky="nsew"
            )

    def _kpi_card(self, parent, icon, label, value, color):
        card = ctk.CTkFrame(parent, fg_color=BG_MEDIUM, corner_radius=10,
                            border_width=1, border_color=BORDER_COLOR)
        # Barra de acento no topo
        tk.Frame(card, bg=color, height=3).pack(fill="x", side="top")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=12, pady=(8, 12))

        ctk.CTkLabel(inner, text=icon,
                     font=ctk.CTkFont(size=16),
                     text_color=color).pack(anchor="w")

        ctk.CTkLabel(inner, text=value,
                     font=ctk.CTkFont(FONT_FAMILY, 26, "bold"),
                     text_color=TEXT_PRIMARY).pack(anchor="w", pady=(2, 0))

        ctk.CTkLabel(inner, text=label,
                     font=ctk.CTkFont(FONT_FAMILY, 10),
                     text_color=TEXT_SECONDARY).pack(anchor="w")
        return card

    # ── Painéis centrais (gráfico + empréstimos) ──────────────────────────────

    def _build_main_panels(self, parent, stats):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="both", expand=True, padx=20, pady=16)
        row.grid_columnconfigure(0, weight=6)
        row.grid_columnconfigure(1, weight=4)
        row.grid_rowconfigure(0, weight=1)

        # Painel esquerdo: gráfico
        left = ctk.CTkFrame(row, fg_color=BG_MEDIUM, corner_radius=12,
                            border_width=1, border_color=BORDER_COLOR)
        left.grid(row=0, column=0, padx=(0, 8), sticky="nsew")
        self._panel_title(left, "📊  Distribuição do Acervo")
        self._build_chart(left, stats)

        # Painel direito: empréstimos
        right = ctk.CTkFrame(row, fg_color=BG_MEDIUM, corner_radius=12,
                             border_width=1, border_color=BORDER_COLOR)
        right.grid(row=0, column=1, padx=(8, 0), sticky="nsew")
        self._panel_title(right, "🔄  Empréstimos Ativos")
        self._build_loans_panel(right)

    def _panel_title(self, parent, text):
        ctk.CTkLabel(parent, text=text,
                     font=ctk.CTkFont(FONT_FAMILY, 13, "bold"),
                     text_color=TEXT_PRIMARY,
                     anchor="w").pack(anchor="w", padx=16, pady=(14, 0))
        tk.Frame(parent, bg=BORDER_COLOR, height=1).pack(fill="x", padx=16, pady=(8, 0))

    # ── Gráfico matplotlib ────────────────────────────────────────────────────

    def _build_chart(self, parent, stats):
        labels = ["Disponíveis", "Emprestados", "Danificados", "Perdidos"]
        values = [
            stats["disponiveis"],
            stats["emprestados"],
            stats["danificados"],
            stats["perdidos"],
        ]
        colors = [SUCCESS, WARNING, ERROR, "#B71C1C"]

        filtered = [(l, v, c) for l, v, c in zip(labels, values, colors) if v > 0]
        if not filtered:
            ctk.CTkLabel(parent, text="Nenhum dado disponível.",
                         text_color=TEXT_SECONDARY).pack(pady=30)
            return

        fl, fv, fc = zip(*filtered)
        total = sum(fv)

        fig = Figure(figsize=(5.8, 3.2), dpi=88)
        fig.patch.set_facecolor(BG_MEDIUM)

        # ── Donut chart (esquerda) ─────────────────────────────────────────────
        ax1 = fig.add_axes([0.02, 0.05, 0.45, 0.90])
        ax1.set_facecolor(BG_MEDIUM)

        wedges, _, autotexts = ax1.pie(
            fv, colors=fc, autopct="%1.0f%%",
            startangle=90, pctdistance=0.78,
            textprops={"fontsize": 8, "color": "#FFFFFF"},
            wedgeprops={"width": 0.52, "edgecolor": BG_DARK, "linewidth": 2}
        )
        for at in autotexts:
            at.set_fontweight("bold")

        # Texto central
        ax1.text(0, 0, f"{total}\nexemp.", ha="center", va="center",
                 fontsize=9, color=TEXT_PRIMARY, fontweight="bold",
                 fontfamily=FONT_FAMILY)

        # ── Barras horizontais (direita) ───────────────────────────────────────
        ax2 = fig.add_axes([0.52, 0.10, 0.46, 0.80])
        ax2.set_facecolor(BG_MEDIUM)

        bars = ax2.barh(fl, fv, color=fc, height=0.55,
                        edgecolor=BG_DARK, linewidth=1.0)
        ax2.set_xlim(0, max(fv) * 1.30)
        ax2.invert_yaxis()

        for spine in ax2.spines.values():
            spine.set_visible(False)
        ax2.tick_params(left=False, bottom=False, labelbottom=False,
                        labelleft=True, pad=4)
        ax2.tick_params(axis="y", labelsize=8, labelcolor=TEXT_SECONDARY)

        for bar, val in zip(bars, fv):
            ax2.text(val + max(fv) * 0.02, bar.get_y() + bar.get_height() / 2,
                     str(val), va="center", ha="left",
                     fontsize=9, color=TEXT_PRIMARY, fontweight="bold")

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().configure(bg=BG_MEDIUM, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=(4, 12))

    # ── Lista de empréstimos ──────────────────────────────────────────────────

    def _build_loans_panel(self, parent):
        loans = self.loan_svc.get_active_loans()[:12]

        if not loans:
            ctk.CTkLabel(parent, text="Nenhum empréstimo ativo.",
                         text_color=TEXT_SECONDARY,
                         font=ctk.CTkFont(FONT_FAMILY, 11)).pack(pady=30)
        else:
            scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent",
                                            corner_radius=0)
            scroll.pack(fill="both", expand=True, padx=0, pady=(4, 0))

            for loan in loans:
                atrasado    = loan.atrasado
                dot_color   = ERROR if atrasado else SUCCESS
                status_text = "ATRASADO" if atrasado else "No prazo"
                status_color = ERROR if atrasado else SUCCESS

                row = ctk.CTkFrame(scroll, fg_color="transparent", corner_radius=0)
                row.pack(fill="x")

                inner = ctk.CTkFrame(row, fg_color=BG_LIGHT if atrasado else "transparent",
                                     corner_radius=6)
                inner.pack(fill="x", padx=12, pady=2)
                inner.grid_columnconfigure(1, weight=1)

                # Ponto colorido
                tk.Frame(inner, bg=dot_color, width=4,
                         height=44).grid(row=0, column=0, rowspan=2,
                                         padx=(8, 10), pady=6, sticky="ns")

                titulo = loan.book_titulo
                if len(titulo) > 28:
                    titulo = titulo[:28] + "…"

                ctk.CTkLabel(inner, text=titulo,
                             font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                             text_color=TEXT_PRIMARY,
                             anchor="w").grid(row=0, column=1, sticky="w",
                                              pady=(6, 0))

                membro = loan.borrower_nome
                if len(membro) > 22:
                    membro = membro[:22] + "…"
                ctk.CTkLabel(inner, text=membro,
                             font=ctk.CTkFont(FONT_FAMILY, 10),
                             text_color=TEXT_SECONDARY,
                             anchor="w").grid(row=1, column=1, sticky="w",
                                              pady=(0, 6))

                ctk.CTkLabel(inner, text=status_text,
                             font=ctk.CTkFont(FONT_FAMILY, 9, "bold"),
                             text_color=status_color,
                             anchor="e").grid(row=0, column=2, rowspan=2,
                                              padx=(6, 12), sticky="e")

        # Link "ver todos"
        tk.Frame(parent, bg=BORDER_COLOR, height=1).pack(fill="x", padx=16, pady=(0, 2))
        ctk.CTkButton(
            parent,
            text="Ver todos os empréstimos  →",
            fg_color="transparent",
            hover_color=BG_LIGHT,
            text_color=GOLD_PRIMARY,
            font=ctk.CTkFont(FONT_FAMILY, 11),
            height=32,
            corner_radius=0,
            command=lambda: self.navigate("loans") if self.navigate else None
        ).pack(fill="x", padx=8, pady=4)
