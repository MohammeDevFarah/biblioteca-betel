"""
Componentes de UI reutilizáveis com a identidade visual da Biblioteca Betel.
"""
import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from app.themes.betel_theme import *


# ── Botões ────────────────────────────────────────────────────────────────────

class PrimaryButton(ctk.CTkButton):
    """Botão principal dourado."""
    def __init__(self, master, text="", command=None, width=120, **kwargs):
        super().__init__(
            master, text=text, command=command, width=width,
            fg_color=GOLD_PRIMARY, hover_color=GOLD_HOVER,
            text_color=TEXT_ON_GOLD, font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
            corner_radius=CORNER_RADIUS, height=36,
            **kwargs
        )


class SecondaryButton(ctk.CTkButton):
    """Botão secundário com borda dourada."""
    def __init__(self, master, text="", command=None, width=120, **kwargs):
        super().__init__(
            master, text=text, command=command, width=width,
            fg_color="transparent", hover_color=BG_LIGHT,
            text_color=GOLD_PRIMARY, border_color=GOLD_PRIMARY, border_width=1,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            corner_radius=CORNER_RADIUS, height=36,
            **kwargs
        )


class DangerButton(ctk.CTkButton):
    """Botão de ação destrutiva."""
    def __init__(self, master, text="", command=None, width=120, **kwargs):
        super().__init__(
            master, text=text, command=command, width=width,
            fg_color=ERROR, hover_color="#C62828",
            text_color="#FFFFFF",
            font=ctk.CTkFont(FONT_FAMILY, 12),
            corner_radius=CORNER_RADIUS, height=36,
            **kwargs
        )


class IconButton(ctk.CTkButton):
    """Botão compacto apenas com ícone/texto curto."""
    def __init__(self, master, text="", command=None, **kwargs):
        super().__init__(
            master, text=text, command=command,
            fg_color="transparent", hover_color=BG_LIGHT,
            text_color=TEXT_SECONDARY, width=32, height=32,
            corner_radius=CORNER_RADIUS,
            **kwargs
        )


# ── Labels ────────────────────────────────────────────────────────────────────

class TitleLabel(ctk.CTkLabel):
    def __init__(self, master, text="", **kwargs):
        super().__init__(
            master, text=text,
            font=ctk.CTkFont(FONT_FAMILY, 20, "bold"),
            text_color=TEXT_PRIMARY,
            **kwargs
        )


class SectionLabel(ctk.CTkLabel):
    def __init__(self, master, text="", **kwargs):
        super().__init__(
            master, text=text,
            font=ctk.CTkFont(FONT_FAMILY, 13, "bold"),
            text_color=GOLD_PRIMARY,
            **kwargs
        )


class FieldLabel(ctk.CTkLabel):
    def __init__(self, master, text="", **kwargs):
        super().__init__(
            master, text=text,
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
            **kwargs
        )


# ── Campos de entrada ─────────────────────────────────────────────────────────

class FormEntry(ctk.CTkEntry):
    def __init__(self, master, placeholder="", width=250, **kwargs):
        super().__init__(
            master, placeholder_text=placeholder, width=width,
            fg_color=BG_LIGHT, border_color=BORDER_COLOR,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_DISABLED,
            height=36, corner_radius=CORNER_RADIUS,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            **kwargs
        )

    def get_value(self) -> str:
        return self.get().strip()

    def set_value(self, value: str):
        self.delete(0, "end")
        self.insert(0, value or "")


class SearchEntry(ctk.CTkEntry):
    """Campo de busca com ícone."""
    def __init__(self, master, placeholder="🔍  Pesquisar...", width=300, **kwargs):
        super().__init__(
            master, placeholder_text=placeholder, width=width,
            fg_color=BG_LIGHT, border_color=GOLD_PRIMARY, border_width=1,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_DISABLED,
            height=38, corner_radius=CORNER_RADIUS,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            **kwargs
        )


class FormTextbox(ctk.CTkTextbox):
    def __init__(self, master, width=250, height=80, **kwargs):
        super().__init__(
            master, width=width, height=height,
            fg_color=BG_LIGHT, border_color=BORDER_COLOR, border_width=1,
            text_color=TEXT_PRIMARY, corner_radius=CORNER_RADIUS,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            **kwargs
        )

    def get_value(self) -> str:
        return self.get("1.0", "end").strip()

    def set_value(self, value: str):
        self.delete("1.0", "end")
        self.insert("1.0", value or "")


class FormComboBox(ctk.CTkComboBox):
    def __init__(self, master, values=None, width=250, **kwargs):
        super().__init__(
            master, values=values or [], width=width,
            fg_color=BG_LIGHT, border_color=BORDER_COLOR, border_width=1,
            button_color=GOLD_PRIMARY, button_hover_color=GOLD_HOVER,
            dropdown_fg_color=BG_MEDIUM, dropdown_hover_color=BG_LIGHT,
            text_color=TEXT_PRIMARY, dropdown_text_color=TEXT_PRIMARY,
            height=36, corner_radius=CORNER_RADIUS,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            **kwargs
        )


# ── Cards de estatística ──────────────────────────────────────────────────────

class StatCard(ctk.CTkFrame):
    """Card de estatística para o dashboard."""
    def __init__(self, master, title="", value="0", icon="📚", color=GOLD_PRIMARY, **kwargs):
        super().__init__(
            master, fg_color=BG_MEDIUM, corner_radius=12,
            border_width=1, border_color=BORDER_COLOR,
            **kwargs
        )
        self._color = color
        self._build(title, value, icon, color)

    def _build(self, title, value, icon, color):
        # Barra colorida lateral
        bar = tk.Frame(self, bg=color, width=5)
        bar.pack(side="left", fill="y", padx=(0, 0))

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, padx=16, pady=16)

        top = ctk.CTkFrame(content, fg_color="transparent")
        top.pack(fill="x")

        ctk.CTkLabel(top, text=icon, font=ctk.CTkFont(size=22),
                     text_color=color).pack(side="left")

        self._value_label = ctk.CTkLabel(
            content, text=value,
            font=ctk.CTkFont(FONT_FAMILY, 28, "bold"),
            text_color=color
        )
        self._value_label.pack(anchor="w", pady=(4, 2))

        ctk.CTkLabel(
            content, text=title,
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY
        ).pack(anchor="w")

    def update_value(self, value: str):
        self._value_label.configure(text=value)


# ── Tabela (Treeview estilizado) ──────────────────────────────────────────────

class StyledTable(ttk.Treeview):
    """Treeview com estilo escuro compatível com o tema Betel."""

    STYLE_NAME = "Betel.Treeview"

    def __init__(self, master, columns: list, headings: list,
                 col_widths: list = None, height: int = 15, **kwargs):
        self._apply_style()
        super().__init__(
            master,
            columns=columns,
            show="headings",
            height=height,
            style=self.STYLE_NAME,
            **kwargs
        )
        for i, (col, heading) in enumerate(zip(columns, headings)):
            w = col_widths[i] if col_widths and i < len(col_widths) else 120
            self.heading(col, text=heading, anchor="w")
            self.column(col, width=w, anchor="w", minwidth=40)

        # Scrollbars
        self._vsb = ttk.Scrollbar(master, orient="vertical", command=self.yview)
        self._hsb = ttk.Scrollbar(master, orient="horizontal", command=self.xview)
        self.configure(yscrollcommand=self._vsb.set, xscrollcommand=self._hsb.set)

        # Tags de linha alternada e destaque
        self.tag_configure("odd",     background="#252525", foreground=TEXT_PRIMARY)
        self.tag_configure("even",    background="#2D2D2D", foreground=TEXT_PRIMARY)
        self.tag_configure("warning", background=WARNING_BG, foreground=WARNING)
        self.tag_configure("error",   background=ERROR_BG,   foreground=ERROR)
        self.tag_configure("success", background=SUCCESS_BG, foreground=SUCCESS)

    def pack_with_scrollbar(self, **kwargs):
        self._vsb.pack(side="right", fill="y")
        self._hsb.pack(side="bottom", fill="x")
        self.pack(fill="both", expand=True, **kwargs)

    def grid_with_scrollbar(self, row, col, **kwargs):
        self.grid(row=row, column=col, sticky="nsew", **kwargs)
        self._vsb.grid(row=row, column=col + 1, sticky="ns")
        self._hsb.grid(row=row + 1, column=col, sticky="ew")

    def load_rows(self, rows: list):
        """Substitui todo o conteúdo da tabela."""
        self.delete(*self.get_children())
        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            row_tags = list(row.get("_tags", [tag]))
            values = [v for k, v in row.items() if not k.startswith("_")]
            self.insert("", "end", values=values, tags=row_tags, iid=row.get("_id"))

    def selected_id(self):
        sel = self.selection()
        return sel[0] if sel else None

    def selected_values(self):
        sel = self.selection()
        if sel:
            return self.item(sel[0])["values"]
        return None

    @classmethod
    def _apply_style(cls):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(cls.STYLE_NAME,
                        background="#252525",
                        foreground=TEXT_PRIMARY,
                        fieldbackground="#252525",
                        rowheight=30,
                        font=(FONT_FAMILY, 11),
                        borderwidth=0)
        style.configure(f"{cls.STYLE_NAME}.Heading",
                        background=BG_LIGHT,
                        foreground=GOLD_PRIMARY,
                        font=(FONT_FAMILY, 11, "bold"),
                        relief="flat",
                        padding=(8, 6))
        style.map(cls.STYLE_NAME,
                  background=[("selected", GOLD_SUBTLE)],
                  foreground=[("selected", GOLD_PRIMARY)])
        style.map(f"{cls.STYLE_NAME}.Heading",
                  background=[("active", BG_MEDIUM)])


# ── Separador decorativo ──────────────────────────────────────────────────────

class GoldSeparator(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=GOLD_PRIMARY, height=2, **kwargs)


# ── Badge de status ───────────────────────────────────────────────────────────

class StatusBadge(ctk.CTkLabel):
    def __init__(self, master, status: str, **kwargs):
        color = STATUS_COLORS.get(status, TEXT_SECONDARY)
        super().__init__(
            master, text=f"  {status}  ",
            fg_color=color + "22",
            text_color=color,
            corner_radius=10,
            font=ctk.CTkFont(FONT_FAMILY, 10, "bold"),
            **kwargs
        )


# ── Toast de notificação ──────────────────────────────────────────────────────

class Toast:
    """Notificação temporária centralizada na janela do aplicativo."""

    @staticmethod
    def show(parent, message: str, kind: str = "success", duration: int = 3000):
        color_map = {
            "success": SUCCESS,
            "error":   ERROR,
            "warning": WARNING,
            "info":    INFO,
        }
        color = color_map.get(kind, INFO)

        top = ctk.CTkToplevel(parent)
        top.overrideredirect(True)
        top.attributes("-topmost", True)
        top.configure(fg_color=BG_MEDIUM)

        frame = ctk.CTkFrame(top, fg_color=BG_MEDIUM, corner_radius=10,
                             border_width=2, border_color=color)
        frame.pack(padx=2, pady=2)

        icon = {"success": "✓", "error": "✗", "warning": "⚠", "info": "ℹ"}.get(kind, "ℹ")
        ctk.CTkLabel(frame,
                     text=f" {icon}  {message} ",
                     font=ctk.CTkFont(FONT_FAMILY, 12),
                     text_color=color).pack(padx=16, pady=10)

        top.update_idletasks()
        w = top.winfo_reqwidth()
        h = top.winfo_reqheight()

        # Centraliza horizontalmente e posiciona perto do rodapé da janela pai
        root = parent.winfo_toplevel()
        root.update_idletasks()
        rx = root.winfo_rootx()
        ry = root.winfo_rooty()
        rw = root.winfo_width()
        rh = root.winfo_height()

        x = rx + (rw - w) // 2
        y = ry + rh - h - 60

        top.geometry(f"+{x}+{y}")
        top.after(duration, top.destroy)
