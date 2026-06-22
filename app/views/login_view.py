"""Tela de login da Biblioteca Betel."""
import tkinter as tk
from pathlib import Path
import customtkinter as ctk
from PIL import Image

from app.themes.betel_theme import *
from app.utils.helpers import center_window, bind_enter, get_app_icon_path
from app.views.widgets import PrimaryButton, FormEntry, FieldLabel, GoldSeparator


IMG_DIR = Path(__file__).parent.parent.parent / "IMG"


class LoginView(ctk.CTk):
    def __init__(self, on_login_success, usernames=None, auth_service=None):
        super().__init__()
        self._on_login_success = on_login_success
        self._usernames = usernames or []
        self._auth = auth_service

        self.title("Biblioteca Betel — Login")
        self.resizable(False, False)
        center_window(self, 440, 620)
        self.configure(fg_color=BG_DARK)
        ico = get_app_icon_path()
        if ico:
            self.after(100, lambda: self.iconbitmap(ico))
        self._build()

    def _build(self):
        # ── Logo ──────────────────────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(pady=(36, 0))

        logo_path = IMG_DIR / "Logo 1 da igreja.png"
        if logo_path.exists():
            img = Image.open(logo_path).resize((96, 96), Image.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(96, 96))
            ctk.CTkLabel(logo_frame, image=ctk_img, text="").pack()

        ctk.CTkLabel(
            logo_frame, text="Biblioteca Betel",
            font=ctk.CTkFont(FONT_FAMILY, 22, "bold"),
            text_color=GOLD_PRIMARY
        ).pack(pady=(10, 0))

        ctk.CTkLabel(
            logo_frame, text="Igreja Batista Betel de Mesquita",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY
        ).pack()

        # ── Separador ─────────────────────────────────────────────────────────
        tk.Frame(self, bg=GOLD_PRIMARY, height=2).pack(fill="x", padx=40, pady=18)

        # ── Formulário ────────────────────────────────────────────────────────
        form = ctk.CTkFrame(self, fg_color=BG_MEDIUM, corner_radius=12)
        form.pack(padx=40, fill="x")

        ctk.CTkLabel(
            form, text="Acesso ao Sistema",
            font=ctk.CTkFont(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_PRIMARY
        ).pack(pady=(20, 16))

        # ── Campo usuário com dropdown ─────────────────────────────────────────
        ctk.CTkLabel(form, text="Usuário",
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=TEXT_SECONDARY,
                     anchor="w").pack(padx=24, fill="x")

        if self._usernames:
            # ComboBox editável com lista de usuários cadastrados
            self.entry_user = ctk.CTkComboBox(
                form,
                values=self._usernames,
                width=340,
                height=38,
                fg_color=BG_LIGHT,
                border_color=GOLD_PRIMARY,
                border_width=1,
                button_color=GOLD_PRIMARY,
                button_hover_color=GOLD_HOVER,
                dropdown_fg_color=BG_MEDIUM,
                dropdown_hover_color=BG_LIGHT,
                dropdown_text_color=TEXT_PRIMARY,
                text_color=TEXT_PRIMARY,
                font=ctk.CTkFont(FONT_FAMILY, 12),
                corner_radius=CORNER_RADIUS,
                command=self._on_user_selected,
            )
            self.entry_user.pack(padx=24, pady=(4, 12))
            # Pré-seleciona o primeiro usuário
            if self._usernames:
                self.entry_user.set(self._usernames[0])
        else:
            # Fallback: campo texto simples
            self.entry_user = FormEntry(form, placeholder="Digite seu usuário", width=340)
            self.entry_user.pack(padx=24, pady=(4, 12))

        # ── Senha ──────────────────────────────────────────────────────────────
        ctk.CTkLabel(form, text="Senha",
                     font=ctk.CTkFont(FONT_FAMILY, 11),
                     text_color=TEXT_SECONDARY,
                     anchor="w").pack(padx=24, fill="x")

        self.entry_pass = FormEntry(
            form, placeholder="Digite sua senha", width=340, show="●"
        )
        self.entry_pass.pack(padx=24, pady=(4, 4))

        # ── Erro ──────────────────────────────────────────────────────────────
        self.lbl_error = ctk.CTkLabel(
            form, text="",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=ERROR
        )
        self.lbl_error.pack(pady=(2, 6))

        # ── Botão entrar ───────────────────────────────────────────────────────
        PrimaryButton(form, text="  Entrar  ", command=self._do_login,
                      width=340).pack(padx=24, pady=(0, 10))

        # ── Esqueci minha senha ────────────────────────────────────────────────
        ctk.CTkButton(
            form,
            text="Esqueci minha senha",
            fg_color="transparent",
            hover_color=BG_LIGHT,
            text_color=TEXT_SECONDARY,
            font=ctk.CTkFont(FONT_FAMILY, 11),
            height=28,
            corner_radius=6,
            command=self._open_forgot_password
        ).pack(pady=(0, 20))

        bind_enter(self.entry_pass, self._do_login)

        # ── Rodapé ────────────────────────────────────────────────────────────
        ctk.CTkLabel(
            self, text="Sistema de Gestão de Acervo — v1.0",
            font=ctk.CTkFont(FONT_FAMILY, 10),
            text_color=TEXT_DISABLED
        ).pack(side="bottom", pady=12)

        # Foca diretamente na senha se já há um usuário selecionado
        if self._usernames:
            self.entry_pass.focus()
        else:
            self.entry_user.focus()

    def _open_forgot_password(self):
        if self._auth:
            ForgotPasswordDialog(self, self._auth)
        else:
            import tkinter.messagebox as mb
            mb.showinfo(
                "Recuperar Senha",
                "Entre em contato com o Administrador Master para redefinir sua senha.",
                parent=self
            )

    def _on_user_selected(self, choice):
        """Ao selecionar usuário no dropdown, move foco para a senha."""
        self.entry_pass.focus()
        self.entry_pass.delete(0, "end")

    def _do_login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()
        if not username or not password:
            self.lbl_error.configure(text="Preencha usuário e senha.")
            return
        self.lbl_error.configure(text="")
        self._on_login_success(username, password)

    def show_error(self, message: str):
        self.lbl_error.configure(text=message)
        self.entry_pass.delete(0, "end")
        self.entry_pass.focus()


# ── Diálogo de recuperação de senha ──────────────────────────────────────────

class ForgotPasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent, auth_service):
        super().__init__(parent)
        self._auth = auth_service
        self._users = auth_service.get_all_users()
        self._active_users = [u for u in self._users if u.active]

        self.title("Recuperar Acesso")
        self.configure(fg_color=BG_DARK)
        self.resizable(True, True)
        self.grab_set()
        center_window(self, 460, 480)
        self._build()

    def _build(self):
        ctk.CTkLabel(
            self, text="🔑  Recuperar Acesso",
            font=ctk.CTkFont(FONT_FAMILY, 16, "bold"),
            text_color=GOLD_PRIMARY
        ).pack(padx=24, pady=(20, 4), anchor="w")

        tk.Frame(self, bg=GOLD_PRIMARY, height=2).pack(fill="x", padx=24, pady=(0, 16))

        body = ctk.CTkFrame(self, fg_color=BG_MEDIUM, corner_radius=12)
        body.pack(fill="both", expand=True, padx=24, pady=(0, 0))

        # Seleção do usuário
        FieldLabel(body, text="Seu usuário:").pack(padx=20, pady=(16, 4), anchor="w")

        usernames = [u.username for u in self._active_users]
        self._cb_user = ctk.CTkComboBox(
            body,
            values=usernames,
            width=400,
            height=38,
            fg_color=BG_LIGHT,
            border_color=GOLD_PRIMARY,
            border_width=1,
            button_color=GOLD_PRIMARY,
            button_hover_color=GOLD_HOVER,
            dropdown_fg_color=BG_MEDIUM,
            dropdown_hover_color=BG_LIGHT,
            dropdown_text_color=TEXT_PRIMARY,
            text_color=TEXT_PRIMARY,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            corner_radius=CORNER_RADIUS,
            command=self._on_user_change,
        )
        self._cb_user.pack(padx=20, pady=(0, 12))
        if usernames:
            self._cb_user.set(usernames[0])

        tk.Frame(body, bg=SEPARATOR, height=1).pack(fill="x", padx=20, pady=(4, 12))

        # Área dinâmica (muda conforme o tipo de usuário)
        self._dynamic = ctk.CTkFrame(body, fg_color="transparent")
        self._dynamic.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        # Botão fechar
        btn_fr = ctk.CTkFrame(self, fg_color="transparent")
        btn_fr.pack(fill="x", padx=24, pady=16)
        ctk.CTkButton(
            btn_fr, text="Fechar",
            fg_color=BG_LIGHT, hover_color=BG_MEDIUM,
            text_color=TEXT_SECONDARY,
            font=ctk.CTkFont(FONT_FAMILY, 12),
            height=36, corner_radius=CORNER_RADIUS,
            command=self.destroy
        ).pack(side="right")

        if usernames:
            self._on_user_change(usernames[0])

    def _on_user_change(self, username: str):
        for w in self._dynamic.winfo_children():
            w.destroy()

        user = next((u for u in self._active_users if u.username == username), None)
        if not user:
            return

        if user.role == "ADMIN_MASTER":
            self._build_master_recovery(user)
        else:
            self._build_admin_info(user)

    def _build_admin_info(self, user):
        """Mostra contatos dos admin masters para usuários comuns."""
        ctk.CTkLabel(
            self._dynamic,
            text="ℹ  Como recuperar sua senha:",
            font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
            text_color=TEXT_PRIMARY
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            self._dynamic,
            text="Solicite a um Administrador Master que acesse:\n"
                 "⚙  Administração → Usuários → selecione seu\n"
                 "usuário → Alterar Senha",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=TEXT_SECONDARY,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        masters = [u for u in self._active_users if u.role == "ADMIN_MASTER"]
        if masters:
            ctk.CTkLabel(
                self._dynamic,
                text="Administradores Master ativos:",
                font=ctk.CTkFont(FONT_FAMILY, 11, "bold"),
                text_color=TEXT_PRIMARY
            ).pack(anchor="w", pady=(4, 4))
            for m in masters:
                ctk.CTkLabel(
                    self._dynamic,
                    text=f"  •  {m.full_name}",
                    font=ctk.CTkFont(FONT_FAMILY, 11),
                    text_color=GOLD_PRIMARY
                ).pack(anchor="w")

    def _build_master_recovery(self, user):
        """Formulário de recuperação via chave de emergência."""
        ctk.CTkLabel(
            self._dynamic,
            text="🔐  Redefinição de Emergência",
            font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
            text_color=GOLD_PRIMARY
        ).pack(anchor="w", pady=(0, 4))

        key_path = self._auth.get_recovery_key_path()
        ctk.CTkLabel(
            self._dynamic,
            text=f"A chave está em:\n{key_path}",
            font=ctk.CTkFont(FONT_FAMILY, 10),
            text_color=TEXT_SECONDARY,
            wraplength=380,
            justify="left"
        ).pack(anchor="w", pady=(0, 12))

        FieldLabel(self._dynamic, text="Chave de Recuperação:").pack(anchor="w")
        self._e_key = FormEntry(self._dynamic, width=400, show="●")
        self._e_key.pack(fill="x", pady=(4, 10))

        FieldLabel(self._dynamic, text="Nova Senha (mín. 6 caracteres):").pack(anchor="w")
        self._e_pwd = FormEntry(self._dynamic, width=400, show="●")
        self._e_pwd.pack(fill="x", pady=(4, 10))

        FieldLabel(self._dynamic, text="Confirmar Nova Senha:").pack(anchor="w")
        self._e_pwd2 = FormEntry(self._dynamic, width=400, show="●")
        self._e_pwd2.pack(fill="x", pady=(4, 4))

        self._lbl_msg = ctk.CTkLabel(
            self._dynamic, text="",
            font=ctk.CTkFont(FONT_FAMILY, 11),
            text_color=ERROR, wraplength=380
        )
        self._lbl_msg.pack(anchor="w", pady=(4, 0))

        ctk.CTkButton(
            self._dynamic,
            text="Redefinir Senha",
            fg_color=GOLD_PRIMARY,
            hover_color=GOLD_HOVER,
            text_color=TEXT_ON_GOLD,
            font=ctk.CTkFont(FONT_FAMILY, 12, "bold"),
            height=38,
            corner_radius=CORNER_RADIUS,
            command=lambda u=user: self._do_reset(u)
        ).pack(fill="x", pady=(10, 0))

    def _do_reset(self, user):
        key  = self._e_key.get()
        pwd  = self._e_pwd.get()
        pwd2 = self._e_pwd2.get()

        if not key:
            self._lbl_msg.configure(text="Informe a chave de recuperação.")
            return
        if not pwd:
            self._lbl_msg.configure(text="Informe a nova senha.")
            return
        if pwd != pwd2:
            self._lbl_msg.configure(text="As senhas não coincidem.")
            return

        ok, msg = self._auth.emergency_reset_password(user.username, key, pwd)
        if ok:
            self._lbl_msg.configure(text=msg, text_color=SUCCESS)
            self._e_key.delete(0, "end")
            self._e_pwd.delete(0, "end")
            self._e_pwd2.delete(0, "end")
        else:
            self._lbl_msg.configure(text=msg, text_color=ERROR)
