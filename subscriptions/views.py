# imports
from django.views.generic import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .stripe_service import StripeService
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.conf import settings
from django.http import JsonResponse

# constants
from .constants import SUBSCRIPTION_STATUS

# models
from subscriptions.models import Subscription
from users.models import User


class CheckoutView(View):
    stripe_service = StripeService()

    def is_educational_email(self, email):
        # List of known educational email domains
        educational_domains = ["edu", "ac", "school", "college"]

        # Extract the domain from the email address
        domain = email.split("@")[-1].lower()

        # Check if the domain is in the list of educational domains
        for edu_domain in educational_domains:
            if edu_domain in domain:
                return True
        return False

    def get(self, request, price_id, *args, **kwargs):
        if request.user.is_authenticated:
            if not request.user.email_verified:
                messages.error(
                    request,
                    "Please verify your account, in order to enjoy our services.",
                )
                return redirect("dashboard:dashboard")
            if request.user.is_subscribed:
                return redirect("subscriptions:manage_subscription")
            user = request.user
            if user.stripe_customer_id:
                stripe_customer_id = user.stripe_customer_id
            else:
                stripe_customer_id = self.stripe_service.create_customer(user.email)
                if stripe_customer_id:
                    user.stripe_customer_id = stripe_customer_id
                    user.save()
                else:
                    messages.error(
                        request,
                        "There is some error while subscribing, please try again",
                    )
                    return redirect("pages:home")
            if price_id == "price_1OUPV1HizDHn8BHXaq5jdKWB":
                if not self.is_educational_email(request.user.email):
                    print("sssssssssssssssssssssssss")
                    messages.error(
                        request,
                        "You don't have a valid educational email, please subscribe to our Premium pacakage.",
                    )
                    return redirect("pages:home")
            if Subscription.objects.filter(
                user=user, status__in=["active", "unpaid", "paused", "inactive"]
            ).exists():
                return redirect("subscriptions:manage_subscription")
            checkout_session = self.stripe_service.create_session(
                stripe_customer_id, price_id, "http://127.0.0.1:8000/"
            )
            if checkout_session:
                return redirect(checkout_session.url, code=303)
            else:
                messages.error(
                    request,
                    "There is some error while subscribing, please try again",
                )
                return redirect("pages:home")
        return redirect("users:login")


@method_decorator(csrf_exempt, name="dispatch")
class WebhookView(View):
    stripe_service = StripeService()
    stripe = stripe_service.get_stripe()

    def post(self, request, *args, **kwargs):
        payload = request.body.decode("utf-8")

        # Retrieve the event by verifying the signature using the raw body and secret if webhook signing is configured.
        signature = request.headers.get("stripe-signature")
        try:
            event = self.stripe.Webhook.construct_event(
                payload=payload,
                sig_header=signature,
                secret=settings.STRIPE_WEBHOOK_SECRET,
            )
            data = event["data"]
        except Exception as e:
            return e
        # Get the type of webhook event sent - used to check the status of PaymentIntents.
        event_type = event["type"]
        data_object = data["object"]
        user = User.objects.filter(stripe_customer_id=data_object.customer).first()

        if event_type == "invoice.paid":
            retrieve_subscription = self.stripe_service.retrieve_subscription(
                data_object["subscription"],
            )
            retrieve_product = self.stripe_service.retrieve_product(
                retrieve_subscription["items"].data[0].price.product
            )

            if retrieve_subscription.status == "active":
                if Subscription.objects.filter(
                    user=user, status__in=["active", "unpaid"]
                ).exists():
                    subscription = Subscription.objects.filter(
                        user=user, status__in=["active", "unpaid"]
                    ).first()
                    subscription.subscription_id = retrieve_subscription.id
                    subscription.status = SUBSCRIPTION_STATUS["ACTIVE"]
                    subscription.price_id = (
                        retrieve_subscription["items"].data[0].price.id
                    )
                    subscription.unit_amount = (
                        retrieve_subscription["items"].data[0].price.unit_amount
                    )
                    subscription.stripe_subscription = retrieve_subscription
                    subscription.stripe_product = retrieve_product
                    subscription.save()
                else:
                    subscription = Subscription.objects.create(
                        user=user,
                        subscription_id=retrieve_subscription.id,
                        status=SUBSCRIPTION_STATUS["ACTIVE"],
                        unit_amount=(
                            retrieve_subscription["items"].data[0].price.unit_amount
                        ),
                        price_id=retrieve_subscription["items"].data[0].price.id,
                        stripe_subscription=retrieve_subscription,
                        stripe_product=retrieve_product,
                    )

                user.is_subscribed = True
                user.save()

        if event_type == "invoice.payment_failed":
            pass
        if event_type == "customer.updated":
            pass

        # if event_type == "checkout.session.completed":
        #     if data_object.mode == "setup":
        #         session_id = data_object.id
        #         session = self.stripe_service.checkout.Session.retrieve(session_id)
        #         setup_intent_id = session.setup_intent
        #         setup_intent = self.stripe_service.SetupIntent.retrieve(setup_intent_id)
        #         customer_id = setup_intent.customer
        #         subscription_id = setup_intent.metadata.subscription_id
        #         payment_method_id = setup_intent.payment_method

        #         self.stripe_service.Customer.modify(
        #             customer_id,
        #             invoice_settings={"default_payment_method": payment_method_id},
        #         )
        #         self.stripe_service.Subscription.modify(
        #             subscription_id,
        #             default_payment_method=payment_method_id,
        #         )

        #         retrieve_subscription = self.stripe_service.retrieve_subscription(
        #             subscription_id=subscription_id
        #         )
        #         if retrieve_subscription.status == "unpaid":
        #             latest_invoice = self.stripe_service.retrieve_invoice(
        #                 retrieve_subscription.latest_invoice
        #             )
        #             if latest_invoice.status == "draft":
        #                 self.stripe_service.Invoice.modify(
        #                     latest_invoice.id,
        #                     auto_advance=True,
        #                 )
        #                 self.stripe_service.Invoice.finalize_invoice(
        #                     latest_invoice.id,
        #                 )
        #             self.stripe_service.Invoice.pay(latest_invoice.id)
        #     else:
        #         pass

        if event_type == "customer.subscription.updated":
            if Subscription.objects.filter(subscription_id=data_object.id).exists():
                subscription = Subscription.objects.filter(
                    subscription_id=data_object.id
                ).first()
                subscription.stripe_subscription = data_object
                if data_object.status == "unpaid":
                    subscription.status = "unpaid"
                    user.is_subscribed = False
                elif data_object.status == "active":
                    subscription.status = "active"
                    user.is_subscribed = True
                user.save()
                subscription.save()

        if event_type == "customer.subscription.deleted":
            if Subscription.objects.filter(subscription_id=data_object.id).exists():
                subscription = Subscription.objects.filter(
                    subscription_id=data_object.id
                ).first()
                subscription.status = "cancelled"
                subscription.stripe_subscription = data_object
                subscription.save()
                user.is_subscribed = False
                user.save()
        return JsonResponse({"message": "Webhook received successfully"})


class ManageSubscriptionView(View):
    stripe_service = StripeService()
    stripe = stripe_service.get_stripe()

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            session = self.stripe.billing_portal.Session.create(
                customer=request.user.stripe_customer_id,
                return_url="http://127.0.0.1:8000/dashboard/",
            )
            return redirect(session.url)
        return redirect("users:login")
