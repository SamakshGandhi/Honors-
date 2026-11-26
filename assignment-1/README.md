# Assignment 1 — Multi-Gateway Payment Processing Engine

**Samaksh Gandhi — A1 B3 48**

## Objective

Design a decoupled, extensible console payment simulator in Python using **Abstract Factory** and **Registry** design patterns. The application routes simulated INR payments dynamically across gateways (`Stripe`, `Razorpay`) and payment instruments (`card`, `upi`) without tight coupling in client code.

## Architecture

```text
CLI Client
  └── AggregatorFactory.get_aggregator_object(gateway)
        ├── StripeAggregator   (2.9% fee) ──► StripeFactory   ──► StripeCardPayment / StripeUPIPayment
        └── RazorpayAggregator (2.0% fee) ──► RazorpayFactory ──► RazorpayCardPayment / RazorpayUPIPayment
```

- **`PaymentMethod` (ABC):** Defines `get_details()` and `pay(amount)`. `CardPayment` normalizes 16-digit dummy numbers (masking all but the last 4 digits) and `UPIPayment` validates handle syntax (masking the user prefix).
- **`FactoryPaymentMethod` (ABC):** Maps method keys (`"card"`, `"upi"`) to concrete gateway payment classes via `get_payment_object(method_type, **kwargs)`.
- **`Aggregator` (ABC):** Binds a gateway name, processing fee percentage, and `payment_factory`; `call_get_payment_object()` delegates creation, executes `pay()`, and prints the fee/net settlement breakdown.
- **`AggregatorFactory`:** Resolves registered gateways dynamically and exposes `register(name, aggregator_class)` so new gateways (such as PayPal) can be plugged in without modifying factory internals.

## Example Walkthrough

Run from this directory:

```bat
py main.py
```

Sample inputs (one per prompt):

```text
razorpay
upi
samaksh@okaxis
2500
stripe
card
0000 0000 0000 4242
1500
exit
```

Expected output:

```text
[Razorpay] Approved INR 2500.00 via UPI ****@okaxis.
Settlement (Razorpay) -> Gross: INR 2500.00 | Fee (2.0%): INR 50.00 | Net: INR 2450.00
[Stripe] Approved INR 1500.00 via Card ending in 4242.
Settlement (Stripe) -> Gross: INR 1500.00 | Fee (2.9%): INR 43.50 | Net: INR 1456.50
```
