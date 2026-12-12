from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from catalog.views import CategoryViewSet, ProductViewSet, SellerProductViewSet

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"products", ProductViewSet, basename="product")
router.register(r"seller/products", SellerProductViewSet, basename="seller-products")

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="ShopSphere API",
        default_version="v1",
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/cart/", include("cart.urls")),    
    path("api/auth/", include("accounts.urls")),
    path("api/user/", include("user_features.urls")),
    
    path("api/orders/", include("orders.urls")),
    path("api/dashboard/", include("dashboard.urls")),
    
    path("api/", include(router.urls)),
    
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0)),
]
