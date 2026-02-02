from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'equipment', views.EquipmentViewSet, basename='equipment')
router.register(r'history', views.HistoryViewSet, basename='history')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('upload/', views.UploadCSVView.as_view(), name='upload'),
    path('summary/', views.SummaryView.as_view(), name='summary'),
    path('summary/<int:upload_id>/', views.SummaryView.as_view(), name='summary-detail'),
    path('report/pdf/', views.GeneratePDFView.as_view(), name='pdf-report'),
    path('report/pdf/<int:upload_id>/', views.GeneratePDFView.as_view(), name='pdf-report-detail'),
]
