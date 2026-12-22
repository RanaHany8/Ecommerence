import logging

from django.contrib.auth import authenticate, get_user_model
from django.db import DatabaseError, IntegrityError, transaction
from rest_framework.exceptions import APIException
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.decorators import api_view
from .models import Wallet, Payment
from .serializers import WalletSerializer
from .serializers import (
    ProfileSerializer,
    RegisterSerializer,
    SellerSerializer,
    BecomeSellerSerializer,
    SellerDashboardSerializer,
    SellerEarningsSerializer,
    PaymentSerializer,
)
from django.core.mail import EmailMultiAlternatives
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from .tokens import account_activation_token
from .emails import activation_email_html, activation_email_plain
from .models import Seller, Payout
from catalog.models import Product
from .serializers import SellerDashboardSerializer, PayoutSerializer
from decimal import Decimal

User = get_user_model()
logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        user = None
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)

            with transaction.atomic():
                user = serializer.save()
                user.is_active = False
                user.save(update_fields=["is_active"])

            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = account_activation_token.make_token(user)
            activation_link = f"http://localhost:4200/activate/{uid}/{token}"
            message = EmailMultiAlternatives(
                subject="Activate your ShopSphere account",
                body=activation_email_plain(activation_link),
                from_email="shazahamdy011@gmail.com",
                to=[user.email],
            )
            message.attach_alternative(
                activation_email_html(activation_link, user.username),
                "text/html",
            )
            try:
                email_sent = message.send()
            except Exception:
                logger.exception("Activation email delivery failed during account registration")
                self._delete_unactivated_user(user)
                return Response(
                    {"detail": "We couldn't send the activation email. Please try again later."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            if not email_sent:
                self._delete_unactivated_user(user)
                return Response(
                    {"detail": "We couldn't send the activation email. Please try again later."},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )

            return Response({"message": "Check your email to activate your account"})
        except APIException:
            raise
        except IntegrityError:
            logger.info("Registration rejected due to a database uniqueness conflict")
            return Response(
                {"detail": "A user with this username or email already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except DatabaseError:
            logger.exception("Database error during account registration")
            self._delete_unactivated_user(user)
            return Response(
                {"detail": "Registration is temporarily unavailable. Please try again later."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except Exception:
            logger.exception("Unexpected error during account registration")
            self._delete_unactivated_user(user)
            return Response(
                {"detail": "We couldn't complete registration because of a server error. Please try again later."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @staticmethod
    def _delete_unactivated_user(user):
        if user is None or user.is_active:
            return
        try:
            user.delete()
        except Exception:
            logger.exception("Could not remove incomplete inactive account after registration failure")


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get("email", "").strip()
        password = request.data.get("password", "")

        user = User.objects.filter(email__iexact=email).first()

        if not user:
            return Response({"detail": "User not found."}, status=404)

        authenticated_user = authenticate(
            request, username=user.username, password=password
        )

        if not authenticated_user:
            return Response({"detail": "Invalid credentials."}, status=401)

        refresh = RefreshToken.for_user(authenticated_user)

        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": {
                    "id": authenticated_user.id,
                    "username": authenticated_user.username,
                    "email": authenticated_user.email,
                },
            }
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.profile


class BecomeSellerView(generics.CreateAPIView):
    serializer_class = BecomeSellerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):

        if Seller.objects.filter(user=request.user).exists():
            return Response(
                {"message": "You are already a seller"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        seller = Seller.objects.create(
            user=request.user,
            store_name=request.data.get("store_name"),
            phone=request.data.get("phone"),
            address=request.data.get("address"),
        )

        serializer = SellerSerializer(seller)

        return Response(serializer.data)


class SellerProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = SellerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.seller


@api_view(["GET"])
def activate_account(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except:
        return Response({"error": "Invalid link"}, status=400)

    if account_activation_token.check_token(user, token):
        user.is_active = True
        user.save()
        return Response({"message": "Account activated"}, status=200)

    return Response({"error": "Invalid or expired token"}, status=400)


class SellerDashboardView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        seller = request.user.seller

        products = Product.objects.filter(seller=seller)

        data = {
            "store_name": seller.store_name,
            "products_count": products.count(),
            "total_stock": sum(product.stock for product in products),
            "out_of_stock_products": products.filter(stock=0).count(),
        }

        serializer = SellerDashboardSerializer(data)

        return Response(serializer.data)


class WalletView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        seller = request.user.seller

        wallet, created = Wallet.objects.get_or_create(seller=seller)

        serializer = WalletSerializer(wallet)

        return Response(serializer.data)


class SellerEarningsView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        seller = request.user.seller

        products = seller.products.all()

        total_earnings = Decimal("0.00")

        for product in products:
            total_earnings += product.price

        wallet = seller.wallet

        data = {
            "total_earnings": total_earnings,
            "wallet_balance": wallet.balance,
            "products_count": products.count(),
        }

        serializer = SellerEarningsSerializer(data)

        return Response(serializer.data)


class PayoutListCreateView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        payouts = request.user.seller.payouts.all()

        serializer = PayoutSerializer(payouts, many=True)

        return Response(serializer.data)

    def post(self, request):

        seller = request.user.seller

        payout = Payout.objects.create(seller=seller, amount=request.data.get("amount"))

        serializer = PayoutSerializer(payout)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PaymentListCreateView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        payments = request.user.seller.payments.all()

        serializer = PaymentSerializer(payments, many=True)

        return Response(serializer.data)

    def post(self, request):

        payment = Payment.objects.create(
            seller=request.user.seller,
            amount=request.data.get("amount"),
            payment_method=request.data.get("payment_method", "cash_on_delivery"),
        )

        serializer = PaymentSerializer(payment)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
