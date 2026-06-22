"""Tela de administração do sistema (usuários e logs)."""
import tkinter as tk
import customtkinter as ctk

from app.themes.betel_theme import *
from app.utils.helpers import show_message, ask_confirm
from app.utils.validators import validate_required, validate_password
from app.views.widgets import (
    PrimaryButton, SecondaryButton, DangerButton,
    FormEntry, FormComboBox,
    TitleLabel, FieldLabel, GoldSeparator, StyledTable, Toast
)


class AdminView(ctk.CTkFrame):
    def __init__(self, master, auth):
        super().__init__(master, fg_color=BG_DARK, corner_radius=0)
        self.auth = auth
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 8))
        TitleLabel(header, text="⚙  Administração").pack(side="left")

        GoldSeparator(self).grid(row=1, column=0, sticky="ew", padx=24)

        tabs = ctk.CTkTabview(
            self, fg_color=BG_MEDIUM,
            segmented_button_fg_color=BG_LIGHT,
            segmented_button_selected_color=GOLD_PRIMARY,
            segmented_button_selected_hover_color=GOLD_HOVER,
            segmented_button_unselected_color=BG_LIGHT,
            segmented_button_unselected_hover_color=BG_MEDIUM,
            text_color=TEXT_PRIMARY,
            corner_radius=10
        )
        tabs.grid(row=2, column=0, sticky="nsew", padx=24, pady=16)

        tabs.add("👤  Usuários")
        tabs.add("📋  Logs do Sistema")

        self._build_users_tab(tabs.tab("👤  Usuários"))
        self._build_logs_tab(tabs.tab("📋  Logs do Sistema"))

    # ── Aba de Usuários ────────────────────────────────────────────────────────

    def _build_users_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(8, 8))

        if self.auth.is_master:
            PrimaryButton(top, text="＋  Novo Administrador",
                          command=self._open_user_form).pack(side="left")

        ctk.CTkLabel(top,
                     text=f"Logado como: {self.auth.current_user.full_name} ({self.auth.current_user.role_display})",
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=TEXT_SECONDARY).pack(side="right")

        tbl_fr = ctk.CTkFrame(parent, fg_color="transparent")
        tbl_fr.grid(row=1, column=0, sticky="nsew")
        tbl_fr.grid_columnconfigure(0, weight=1)
        tbl_fr.grid_rowconfigure(0, weight=1)

        self.user_table = StyledTable(
            tbl_fr,
            columns=["nome", "usuario", "perfil", "status"],
            headings=["Nome Completo", "Usuário", "Perfil", "Status"],
            col_widths=[230, 150, 130, 100],
        )
        self.user_table.pack_with_scrollbar()
        self.user_table.bind("<<TreeviewSelect>>", self._on_user_select)

        # Ações
        btn_fr = ctk.CTkFrame(parent, fg_color="transparent")
        btn_fr.grid(row=2, column=0, sticky="ew", pady=(8, 0))

        self.btn_change_pwd = SecondaryButton(
            btn_fr, text="🔑  Alterar Senha",
            command=self._change_password, state="disabled", width=160
        )
        self.btn_change_pwd.pack(side="left", padx=(0, 8))

        if self.auth.is_master:
            self.btn_deactivate = DangerButton(
                btn_fr, text="Desativar",
                command=self._deactivate_user, state="disabled", width=100
            )
            self.btn_deactivate.pack(side="left")

        self._selected_user_id = None
        self._load_users()

    def _load_users(self):
        users = self.auth.get_all_users()
        rows = []
        for u in users:
            tag = "odd" if len(rows) % 2 else "even"
            if not u.active:
                tag = "error"
            rows.append({
                "nome":    u.full_name,
                "usuario": u.username,
                "perfil":  u.role_display,
                "status":  "Ativo" if u.active else "Inativo",
                "_id":     str(u.id),
                "_tags":   [tag],
            })
        self.user_table.load_rows(rows)

    def _on_user_select(self, event=None):
        iid = self.user_table.selected_id()
        if iid:
            self._selected_user_id = int(iid)
            is_me = self._selected_user_id == self.auth.current_user.id
            self.btn_change_pwd.configure(state="normal")
            if self.auth.is_master and hasattr(self, "btn_deactivate"):
                self.btn_deactivate.configure(
                    state="disabled" if is_me else "normal"
                )

    def _open_user_form(self):
        UserFormDialog(self, self.auth, on_save=lambda msg: (self._load_users(), Toast.show(self.winfo_toplevel(), msg)))

    def _change_password(self):
        if not self._selected_user_id:
            return
        ChangePasswordDialog(self, self.auth, self._selected_user_id,
                             on_success=lambda msg: Toast.show(self.winfo_toplevel(), msg))

    def _deactivate_user(self):
        if not self._selected_user_id:
            return
        if not ask_confirm(self, "Desativar Usuário",
                           "Deseja desativar este administrador?"):
            return
        ok, msg = self.auth.deactivate_user(self._selected_user_id)
        if ok:
            self._load_users()
            Toast.show(self.winfo_toplevel(), msg)
        else:
            show_message(self, "Erro", msg, "error")

    # ── Aba de Logs ────────────────────────────────────────────────────────────

    def _build_logs_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        tbl_fr = ctk.CTkFrame(parent, fg_color="transparent")
        tbl_fr.grid(row=0, column=0, sticky="nsew")
        tbl_fr.grid_columnconfigure(0, weight=1)
        tbl_fr.grid_rowconfigure(0, weight=1)

        self.log_table = StyledTable(
            tbl_fr,
            columns=["timestamp", "usuario", "modulo", "acao"],
            headings=["Data/Hora", "Usuário", "Módulo", "Ação"],
            col_widths=[140, 110, 100, 400],
        )
        self.log_table.pack_with_scrollbar()

        from app.services.log_service import LogService
        logs = LogService().get_recent(limit=200)
        rows = []
        for lg in logs:
            rows.append({
                "timestamp": lg["timestamp"][:16] if lg["timestamp"] else "—",
                "usuario":   lg["username"] or "sistema",
                "modulo":    lg["module"] or "—",
                "acao":      lg["action"],
                "_id":       str(lg["id"]),
            })
        self.log_table.load_rows(rows)


# ── Formulário de novo administrador ─────────────────────────────────────────

class UserFormDialog(ctk.CTkToplevel):
    def __init__(self, parent, auth, on_save=None):
        super().__init__(parent)
        self.auth    = auth
        self.on_save = on_save

        self.title("Novo Administrador")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(True, True)
        self.grab_set()
        from app.utils.helpers import center_window
        center_window(self, 460, 580)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Criar Administrador",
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

        self.e_nome  = field(0, "Nome Completo *", FormEntry(body, width=380))
        self.e_user  = field(1, "Nome de Usuário *", FormEntry(body, width=380))
        self.e_pwd   = field(2, "Senha * (mín. 6 caracteres)", FormEntry(body, width=380, show="●"))
        self.e_pwd2  = field(3, "Confirmar Senha *", FormEntry(body, width=380, show="●"))

        FieldLabel(body, text="Perfil").grid(row=8, column=0, sticky="w", pady=(6, 0))
        self.cb_role = FormComboBox(body, values=["Admin", "Admin Master"], width=380)
        self.cb_role.grid(row=9, column=0, sticky="ew", pady=(2, 0))
        self.cb_role.set("Admin")

        self.lbl_msg = ctk.CTkLabel(body, text="",
                                    font=ctk.CTkFont(FONT_FAMILY, 11),
                                    text_color=ERROR, wraplength=380)
        self.lbl_msg.grid(row=10, column=0, pady=(8, 0))

        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        PrimaryButton(btn_fr, text="Criar", command=self._save).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy).pack(side="right")

    def _save(self):
        nome  = self.e_nome.get_value()
        uname = self.e_user.get_value()
        pwd   = self.e_pwd.get()
        pwd2  = self.e_pwd2.get()
        role_display = self.cb_role.get()
        role = "ADMIN_MASTER" if role_display == "Admin Master" else "ADMIN"

        for ok, msg in [
            validate_required(nome,  "Nome Completo"),
            validate_required(uname, "Nome de Usuário"),
            validate_password(pwd),
        ]:
            if not ok:
                self.lbl_msg.configure(text=msg)
                return
        if pwd != pwd2:
            self.lbl_msg.configure(text="As senhas não coincidem.")
            return

        ok, msg = self.auth.create_user(uname, pwd, nome, role)
        if ok:
            if self.on_save:
                self.on_save(msg)
            self.destroy()
        else:
            self.lbl_msg.configure(text=msg)


# ── Diálogo de alteração de senha ─────────────────────────────────────────────

class ChangePasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent, auth, user_id, on_success=None):
        super().__init__(parent)
        self.auth       = auth
        self.user_id    = user_id
        self.on_success = on_success

        self.title("Alterar Senha")
        self.configure(fg_color=BG_MEDIUM)
        self.resizable(True, True)
        self.grab_set()
        from app.utils.helpers import center_window
        center_window(self, 400, 340)
        self._build()

    def _build(self):
        ctk.CTkLabel(self, text="Alterar Senha",
                     font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
                     text_color=TEXT_PRIMARY).pack(padx=24, pady=(20, 4), anchor="w")
        GoldSeparator(self).pack(fill="x", padx=24, pady=(0, 16))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24)
        body.grid_columnconfigure(0, weight=1)

        FieldLabel(body, text="Nova Senha *").grid(row=0, column=0, sticky="w")
        self.e_pwd = FormEntry(body, width=320, show="●")
        self.e_pwd.grid(row=1, column=0, sticky="ew", pady=(4, 12))

        FieldLabel(body, text="Confirmar Senha *").grid(row=2, column=0, sticky="w")
        self.e_pwd2 = FormEntry(body, width=320, show="●")
        self.e_pwd2.grid(row=3, column=0, sticky="ew", pady=(4, 0))

        self.lbl_msg = ctk.CTkLabel(body, text="",
                                    font=ctk.CTkFont(FONT_FAMILY, 11),
                                    text_color=ERROR)
        self.lbl_msg.grid(row=4, column=0, pady=(8, 0))

        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        PrimaryButton(btn_fr, text="Alterar", command=self._save).pack(side="right", padx=(6, 0))
        SecondaryButton(btn_fr, text="Cancelar", command=self.destroy).pack(side="right")

    def _save(self):
        pwd  = self.e_pwd.get()
        pwd2 = self.e_pwd2.get()

        ok, msg = validate_password(pwd)
        if not ok:
            self.lbl_msg.configure(text=msg)
            return
        if pwd != pwd2:
            self.lbl_msg.configure(text="As senhas não coincidem.")
            return

        ok, msg = self.auth.change_password(self.user_id, pwd)
        if ok:
            if self.on_success:
                self.on_success(msg)
            self.destroy()
        else:
            self.lbl_msg.configure(text=msg)
