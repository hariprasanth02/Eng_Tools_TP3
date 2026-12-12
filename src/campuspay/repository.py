"""In-memory wallet repository with atomic transfer operations."""

from typing import Dict
from campuspay.exceptions import (
    AccountNotFoundError,
    DuplicateAccountError,
    InsufficientFundsError,
)
from campuspay.wallet import Wallet


class WalletRepository:

    def __init__(self) -> None:
        self._wallets: Dict[str, Wallet] = {}

    def add_wallet(self, wallet: Wallet) -> None:

        if wallet.student_id in self._wallets:
            raise DuplicateAccountError("Account already exists")

        self._wallets[wallet.student_id] = wallet

    def get_wallet(self, student_id: str) -> Wallet:

        if student_id not in self._wallets:
            raise AccountNotFoundError("Account not found")

        return self._wallets[student_id]

    def clear(self) -> None:
        self._wallets.clear()

    def count(self) -> int:
        return len(self._wallets)

    def transfer(self, from_id: str, to_id: str, amount_cents: int) -> None:

        if amount_cents <= 0:
            raise ValueError("Amount must be positive")

        if from_id == to_id:
            raise ValueError("Cannot transfer to the same account")

        sender = self.get_wallet(from_id)
        receiver = self.get_wallet(to_id)

        if sender.balance_cents < amount_cents:
            raise InsufficientFundsError("Insufficient funds")

        sender.balance_cents -= amount_cents
        receiver.balance_cents += amount_cents