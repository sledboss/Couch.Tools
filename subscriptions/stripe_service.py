# imports
from datetime import datetime
from django.conf import settings
import stripe

# models
from subscriptions.models import Subscription


class StripeService:
    def __init__(self):
        stripe.api_key = settings.STRIPE_SECRET_KEY
        self.stripe = stripe

    def get_stripe(self):
        return self.stripe

    def retrieve_subscription(self, subscription_id):
        return stripe.Subscription.retrieve(subscription_id)

    def create_customer(self, email):
        try:
            customer = self.stripe.Customer.create(email=email).id
            print("cccccc", customer)
            return customer
        except Exception as ex:
            return None

    def create_session(self, customer_id, price_id, domain_url):
        try:
            checkout_session = stripe.checkout.Session.create(
                customer=customer_id,
                success_url="http://127.0.0.1:8000/dashboard/?session_id={CHECKOUT_SESSION_ID}",
                cancel_url="http://127.0.0.1:8000/dashboard",
                payment_method_types=["card"],
                mode="subscription",
                line_items=[
                    {
                        "price": price_id,
                        "quantity": 1,
                    }
                ],
            )
            return checkout_session
        except Exception as ex:
            return None

    def retrieve_product(self, product_id):
        return stripe.Product.retrieve(product_id)
