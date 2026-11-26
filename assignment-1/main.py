# Samaksh Gandhi — A1 B3 48
"""Extensible multi-gateway payment simulator using Abstract Factory and Registry patterns."""

from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math
import re
from typing import Dict, Type

MAX_PAYMENT_INR = Decimal("1000000000")


class PaymentMethod(ABC):
    """Abstract payment instrument interface."""

    @abstractmethod
    def get_details(self) -> str:
        """Return a masked summary of the payment instrument."""

    @abstractmethod
    def pay(self, amount: float) -> bool:
        """Process a simulated payment for the given INR amount."""


class GatewayPaymentBase(PaymentMethod):
    """Shared validation and approval output for gateway-specific payment instruments."""

    gateway: str = ""

    def pay(self, amount: float) -> bool:
        if not math.isfinite(amount) or not 0 < amount <= float(MAX_PAYMENT_INR):
            return False
        print(f"[{self.gateway}] Approved INR {amount:.2f} via {self.get_details()}.")
        return True


class CardPayment(GatewayPaymentBase):
    """Simulated card payment with 16-digit validation and last-four masking."""

    def __init__(self, card_number: str) -> None:
        normalized = re.sub(r"[\s-]+", "", card_number.strip())
        if not re.fullmatch(r"\d{16}", normalized):
            raise ValueError("Enter a valid 16-digit dummy card number.")
        self.last_four = normalized[-4:]

    def get_details(self) -> str:
        return f"Card ending in {self.last_four}"


class UPIPayment(GatewayPaymentBase):
    """Simulated UPI payment with handle validation and user-part masking."""

    def __init__(self, upi_id: str) -> None:
        cleaned = upi_id.strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]+@[A-Za-z0-9]+", cleaned):
            raise ValueError("Enter a dummy UPI ID such as samaksh@okaxis.")
        _, self.provider = cleaned.split("@", maxsplit=1)

    def get_details(self) -> str:
        return f"UPI ****@{self.provider}"


class RazorpayCardPayment(CardPayment):
    gateway = "Razorpay"


class RazorpayUPIPayment(UPIPayment):
    gateway = "Razorpay"


class StripeCardPayment(CardPayment):
    gateway = "Stripe"


class StripeUPIPayment(UPIPayment):
    gateway = "Stripe"


class FactoryPaymentMethod(ABC):
    """Abstract factory mapping payment method keys to concrete PaymentMethod classes."""

    factory: Dict[str, Type[PaymentMethod]] = {}

    @classmethod
    @abstractmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        key = method_type.strip().lower()
        if key not in cls.factory:
            supported = ", ".join(cls.factory) or "none"
            raise ValueError(f"Unsupported payment method '{method_type}'. Available: {supported}.")
        return cls.factory[key](**kwargs)


class RazorpayFactory(FactoryPaymentMethod):
    """Concrete payment method factory for Razorpay."""

    factory: Dict[str, Type[PaymentMethod]] = {
        "card": RazorpayCardPayment,
        "upi": RazorpayUPIPayment,
    }

    @classmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        return super().get_payment_object(method_type, **kwargs)


class StripeFactory(FactoryPaymentMethod):
    """Concrete payment method factory for Stripe."""

    factory: Dict[str, Type[PaymentMethod]] = {
        "card": StripeCardPayment,
        "upi": StripeUPIPayment,
    }

    @classmethod
    def get_payment_object(cls, method_type: str, **kwargs) -> PaymentMethod:
        return super().get_payment_object(method_type, **kwargs)


class Aggregator(ABC):
    """Abstract payment aggregator delegating instrument creation and fee settlement."""

    name: str
    processing_fee: Decimal

    @property
    @abstractmethod
    def payment_factory(self) -> Type[FactoryPaymentMethod]:
        """Return the concrete FactoryPaymentMethod associated with this aggregator."""

    def call_get_payment_object(self, method_type: str, amount: float, **kwargs) -> bool:
        """Instantiate the payment method via its factory, execute pay(), and print settlement."""
        payment_method = self.payment_factory.get_payment_object(method_type, **kwargs)
        if not payment_method.pay(amount):
            return False

        gross = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        fee = (gross * self.processing_fee / Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        net = gross - fee
        print(
            f"Settlement ({self.name}) -> Gross: INR {gross:.2f} | "
            f"Fee ({self.processing_fee}%): INR {fee:.2f} | Net: INR {net:.2f}"
        )
        return True


class RazorpayAggregator(Aggregator):
    name = "Razorpay"
    payment_factory = RazorpayFactory
    processing_fee = Decimal("2.0")


class StripeAggregator(Aggregator):
    name = "Stripe"
    payment_factory = StripeFactory
    processing_fee = Decimal("2.9")


class AggregatorFactory:
    """Registry-backed factory creating Aggregator instances without modifying client code."""

    factory: Dict[str, Type[Aggregator]] = {
        "stripe": StripeAggregator,
        "razorpay": RazorpayAggregator,
    }

    @classmethod
    def register(cls, name: str, aggregator_class: Type[Aggregator]) -> None:
        """Register a new Aggregator subclass at runtime (Open/Closed extensibility)."""
        key = name.strip().lower()
        if not key or key in cls.factory or not issubclass(aggregator_class, Aggregator):
            raise ValueError("Provide a unique gateway key and an Aggregator subclass.")
        cls.factory[key] = aggregator_class

    @classmethod
    def get_aggregator_object(cls, aggregator_name: str) -> Aggregator:
        """Return a concrete Aggregator instance for the requested gateway key."""
        key = aggregator_name.strip().lower()
        if key not in cls.factory:
            available = ", ".join(cls.factory)
            raise ValueError(f"Unknown gateway '{aggregator_name}'. Choose from: {available}.")
        return cls.factory[key]()


def parse_amount(raw: str) -> Decimal:
    """Validate an INR payment amount up to 1 billion with at most two decimal places."""
    amount = Decimal(raw.strip())
    if not amount.is_finite() or not 0 < amount <= MAX_PAYMENT_INR or amount != round(amount, 2):
        raise ValueError("Amount must be between 0.01 and 1,000,000,000.00 INR (max 2 decimals).")
    return amount


def prompt_credentials(method: str) -> Dict[str, str]:
    """Prompt for method-specific dummy credentials."""
    if method == "card":
        return {"card_number": input("Dummy 16-digit card number: ")}
    if method == "upi":
        return {"upi_id": input("Dummy UPI ID: ")}
    raise ValueError("Unsupported method. Enter 'card' or 'upi'.")


def run_cli() -> None:
    """Run the interactive payment gateway simulation loop."""
    print("=== Multi-Gateway Payment Simulator (Fictitious Inputs Only) ===")
    while True:
        options = " / ".join(AggregatorFactory.factory)
        gateway = input(f"\nSelect gateway ({options} / exit): ").strip().lower()
        if gateway == "exit":
            print("Exiting payment simulator.")
            return
        try:
            aggregator = AggregatorFactory.get_aggregator_object(gateway)
            method = input("Select method (card / upi): ").strip().lower()
            details = prompt_credentials(method)
            amount = parse_amount(input("Amount (INR): "))
            if not aggregator.call_get_payment_object(method, float(amount), **details):
                print("Payment declined.")
        except InvalidOperation:
            print("Invalid numeric amount.")
        except ValueError as err:
            print(f"Error: {err}")


if __name__ == "__main__":
    try:
        run_cli()
    except (EOFError, KeyboardInterrupt):
        print("\nSession closed.")
