"""
Controlador principal da aplicação.
Orquestra o fluxo login → janela principal.
Cada ciclo login/main usa seu próprio mainloop — padrão seguro para CTk.
"""
import customtkinter as ctk
from pathlib import Path

from app.services.auth_service import AuthService
from app.services.book_service import BookService
from app.services.borrower_service import BorrowerService
from app.services.loan_service import LoanService
from app.services.backup_service import BackupService


THEME_PATH = Path(__file__).parent.parent / "themes" / "betel_ctk_theme.json"

# Flag global para controlar o loop principal
_keep_running = True


class AppController:
    def __init__(self):
        self._apply_theme()
        ctk.set_appearance_mode("dark")

        self.auth     = AuthService()
        self.book_svc = BookService(self.auth)
        self.borr_svc = BorrowerService(self.auth)
        self.loan_svc = LoanService(self.auth)
        self.back_svc = BackupService(self.auth)

    def run(self):
        """Loop principal: alterna entre login e janela principal."""
        global _keep_running
        while _keep_running:
            logged_in = self._run_login()
            if not logged_in:
                break
            self._run_main()

    # ── Login ──────────────────────────────────────────────────────────────────

    def _run_login(self) -> bool:
        """Exibe login. Retorna True se autenticado, False se fechou sem logar."""
        from app.views.login_view import LoginView

        self._authenticated = False

        def on_login(username, password):
            ok, msg = self.auth.login(username, password)
            if not ok:
                login_win.show_error(msg)
            else:
                self._authenticated = True
                login_win.destroy()

        # Passa lista de usuários ativos para o dropdown da tela de login
        try:
            usernames = [u.username for u in self.auth.get_all_users() if u.active]
        except Exception:
            usernames = []

        login_win = LoginView(on_login_success=on_login, usernames=usernames,
                              auth_service=self.auth)
        login_win.protocol("WM_DELETE_WINDOW", lambda: (setattr(self, '_keep', False), login_win.destroy()))
        self._keep = True
        login_win.mainloop()
        return self._authenticated

    # ── Janela Principal ───────────────────────────────────────────────────────

    def _run_main(self):
        """Exibe a janela principal. Ao sair, limpa a sessão."""
        from app.views.main_window import MainWindow

        main_win = MainWindow(
            auth_service     = self.auth,
            book_service     = self.book_svc,
            borrower_service = self.borr_svc,
            loan_service     = self.loan_svc,
            backup_service   = self.back_svc,
        )

        def on_close():
            if self.auth.is_logged_in:
                self.auth.logout()
            main_win.destroy()

        main_win.protocol("WM_DELETE_WINDOW", on_close)
        main_win.mainloop()

    # ── Tema ───────────────────────────────────────────────────────────────────

    @staticmethod
    def _apply_theme():
        if THEME_PATH.exists():
            ctk.set_default_color_theme(str(THEME_PATH))
        else:
            ctk.set_default_color_theme("dark-blue")
