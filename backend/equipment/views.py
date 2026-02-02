from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.http import HttpResponse
from .models import Equipment, UploadHistory
from .serializers import (
    EquipmentSerializer, 
    UploadHistorySerializer, 
    UploadHistoryDetailSerializer,
    UserSerializer,
    SummarySerializer
)
from .services import parse_csv, calculate_summary, save_equipment_from_df, generate_pdf_report


class RegisterView(APIView):
    """User registration endpoint"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """User login endpoint"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response(
                {'error': 'Please provide both username and password'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'user': UserSerializer(user).data,
                'token': token.key
            })
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )


class LogoutView(APIView):
    """User logout endpoint"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        request.user.auth_token.delete()
        return Response({'message': 'Successfully logged out'})


class UploadCSVView(APIView):
    """CSV upload endpoint"""
    permission_classes = [AllowAny]  # Allow anonymous uploads for demo
    
    def post(self, request):
        if 'file' not in request.FILES:
            return Response(
                {'error': 'No file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        file = request.FILES['file']
        
        if not file.name.endswith('.csv'):
            return Response(
                {'error': 'File must be a CSV'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Parse CSV
            df = parse_csv(file)
            
            # Create upload history
            user = request.user if request.user.is_authenticated else None
            upload_history = UploadHistory.objects.create(
                user=user,
                filename=file.name,
                total_records=len(df)
            )
            
            # Save equipment data
            save_equipment_from_df(df, upload_history)
            
            # Calculate and save summary
            summary = calculate_summary(upload_history.equipment_list.all())
            upload_history.summary = summary
            upload_history.save()
            
            # Cleanup old uploads (keep last 5)
            UploadHistory.cleanup_old_uploads(user=user)
            
            return Response({
                'message': 'File uploaded successfully',
                'upload_id': upload_history.id,
                'filename': file.name,
                'records': len(df),
                'summary': summary
            }, status=status.HTTP_201_CREATED)
            
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {'error': f'Error processing file: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SummaryView(APIView):
    """Get summary statistics for the latest upload"""
    permission_classes = [AllowAny]
    
    def get(self, request, upload_id=None):
        try:
            if upload_id:
                upload = UploadHistory.objects.get(id=upload_id)
            else:
                # Get the latest upload
                user = request.user if request.user.is_authenticated else None
                if user:
                    upload = UploadHistory.objects.filter(user=user).first()
                else:
                    upload = UploadHistory.objects.filter(user__isnull=True).first()
            
            if not upload:
                return Response(
                    {'error': 'No upload found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            summary = upload.summary
            return Response(summary)
            
        except UploadHistory.DoesNotExist:
            return Response(
                {'error': 'Upload not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for equipment data"""
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        upload_id = self.request.query_params.get('upload_id')
        if upload_id:
            return Equipment.objects.filter(upload_session_id=upload_id)
        
        # Get latest upload
        user = self.request.user if self.request.user.is_authenticated else None
        if user:
            latest = UploadHistory.objects.filter(user=user).first()
        else:
            latest = UploadHistory.objects.filter(user__isnull=True).first()
        
        if latest:
            return Equipment.objects.filter(upload_session=latest)
        return Equipment.objects.none()


class HistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for upload history"""
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return UploadHistoryDetailSerializer
        return UploadHistorySerializer
    
    def get_queryset(self):
        user = self.request.user if self.request.user.is_authenticated else None
        if user:
            return UploadHistory.objects.filter(user=user)
        return UploadHistory.objects.filter(user__isnull=True)


class GeneratePDFView(APIView):
    """Generate PDF report"""
    permission_classes = [AllowAny]
    
    def get(self, request, upload_id=None):
        try:
            if upload_id:
                upload = UploadHistory.objects.get(id=upload_id)
            else:
                user = request.user if request.user.is_authenticated else None
                if user:
                    upload = UploadHistory.objects.filter(user=user).first()
                else:
                    upload = UploadHistory.objects.filter(user__isnull=True).first()
            
            if not upload:
                return Response(
                    {'error': 'No upload found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Generate PDF
            pdf_buffer = generate_pdf_report(upload)
            
            # Return PDF response
            response = HttpResponse(pdf_buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="equipment_report_{upload.id}.pdf"'
            return response
            
        except UploadHistory.DoesNotExist:
            return Response(
                {'error': 'Upload not found'},
                status=status.HTTP_404_NOT_FOUND
            )
