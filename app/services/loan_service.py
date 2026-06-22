"""Serviço de empréstimos e devoluções."""
from datetime import date, timedelta
from typing import List, Optional, Tuple
from ..repositories.loan_repository import LoanRepository
from ..repositories.exemplar_repository import ExemplarRepository
from ..repositories.baixa_repository import BaixaRepository
from ..models.loan import Loan
from ..models.baixa import Baixa
from .log_service import LogService


PRAZO_PADRAO_DIAS = 7


class LoanService:
    def __init__(self, auth_service=None):
        self.loan_repo = LoanRepository()
        self.exemplar_repo = ExemplarRepository()
        self.baixa_repo = BaixaRepository()
        self.log = LogService()
        self.auth = auth_service

    def _uid(self):
        return self.auth.current_user.id if self.auth and self.auth.current_user else None

    def _uname(self):
        return self.auth.current_user.username if self.auth and self.auth.current_user else ""

    # ── Empréstimo ─────────────────────────────────────────────────────────────
    def emprestar(self, exemplar_id: int, borrower_id: int) -> Tuple[bool, str, Optional[Loan]]:
        # Verifica se o membro já tem empréstimo ativo
        ativo = self.loan_repo.get_active_by_borrower(borrower_id)
        if ativo:
            return (
                False,
                f"Esse membro já possui um empréstimo ativo:\n\n"
                f"📖 {ativo.book_titulo}\n"
                f"Exemplar: {ativo.exemplar_codigo}\n"
                f"Devolução prevista: {ativo.data_prevista_devolucao.strftime('%d/%m/%Y') if ativo.data_prevista_devolucao else '-'}",
                None
            )

        # Verifica se o exemplar está disponível
        exemplar = self.exemplar_repo.get_by_id(exemplar_id)
        if not exemplar or exemplar.status != "Disponível":
            return False, "Este exemplar não está disponível para empréstimo.", None

        today = date.today()
        devolucao = today + timedelta(days=PRAZO_PADRAO_DIAS)

        loan = Loan(
            exemplar_id=exemplar_id,
            borrower_id=borrower_id,
            admin_id=self._uid(),
            data_retirada=today,
            data_prevista_devolucao=devolucao,
        )
        loan = self.loan_repo.create(loan)
        self.exemplar_repo.update_status(exemplar_id, "Emprestado")

        # recarrega com joins
        loan = self.loan_repo.get_by_id(loan.id)
        self.log.log(
            action=f"Empréstimo: {loan.exemplar_codigo} → {loan.borrower_nome}",
            details=f"Devolução prevista: {devolucao.strftime('%d/%m/%Y')}",
            module="Empréstimos",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, "Empréstimo registrado com sucesso.", loan

    # ── Devolução ──────────────────────────────────────────────────────────────
    def devolver(self, loan_id: int) -> Tuple[bool, str]:
        loan = self.loan_repo.get_by_id(loan_id)
        if not loan:
            return False, "Empréstimo não encontrado."
        if loan.status != "ativo":
            return False, "Este empréstimo já foi devolvido."
        self.loan_repo.devolver(loan_id)
        self.exemplar_repo.update_status(loan.exemplar_id, "Disponível")
        self.log.log(
            action=f"Devolução: {loan.exemplar_codigo} ← {loan.borrower_nome}",
            module="Empréstimos",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, "Devolução registrada com sucesso."

    # ── Baixa de exemplar (apenas ADMIN_MASTER) ────────────────────────────────
    def baixar_exemplar(self, exemplar_id: int, motivo: str,
                        observacao: str = "") -> Tuple[bool, str]:
        if not (self.auth and self.auth.is_master):
            return False, "Apenas Admin Master pode dar baixa em exemplares."
        exemplar = self.exemplar_repo.get_by_id(exemplar_id)
        if not exemplar:
            return False, "Exemplar não encontrado."
        if exemplar.status == "Emprestado":
            return False, "Não é possível dar baixa: exemplar está emprestado."
        if exemplar.status == "Baixado":
            return False, "Este exemplar já foi baixado."

        # Determina o status final de acordo com o motivo
        status_map = {
            "Perdido":    "Perdido",
            "Danificado": "Danificado",
            "Doado":      "Baixado",
            "Extraviado": "Perdido",
            "Outro":      "Baixado",
        }
        novo_status = status_map.get(motivo, "Baixado")

        baixa = Baixa(
            exemplar_id=exemplar_id,
            motivo=motivo,
            observacao=observacao,
            data=date.today(),
            responsavel_id=self._uid()
        )
        self.baixa_repo.create(baixa)
        self.exemplar_repo.update_status(exemplar_id, novo_status)

        self.log.log(
            action=f"Baixa de exemplar: {exemplar.codigo_exemplar} | Motivo: {motivo}",
            details=observacao,
            module="Acervo",
            user_id=self._uid(),
            username=self._uname()
        )
        return True, f"Exemplar {exemplar.codigo_exemplar} baixado com motivo '{motivo}'."

    # ── Consultas ──────────────────────────────────────────────────────────────
    def get_active_loans(self) -> List[Loan]:
        return self.loan_repo.get_all_active()

    def get_overdue_loans(self) -> List[Loan]:
        return self.loan_repo.get_overdue()

    def get_all_loans(self, limit: int = 200) -> List[Loan]:
        return self.loan_repo.get_all(limit)

    def get_active_by_borrower(self, borrower_id: int) -> Optional[Loan]:
        return self.loan_repo.get_active_by_borrower(borrower_id)

    def get_history_by_borrower(self, borrower_id: int) -> List[Loan]:
        return self.loan_repo.get_history_by_borrower(borrower_id)

    def get_baixas(self) -> List[Baixa]:
        return self.baixa_repo.get_all()

    def count_active(self) -> int:
        return self.loan_repo.count_active()

    def count_overdue(self) -> int:
        return self.loan_repo.count_overdue()
