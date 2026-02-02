from django.db import models
from django.contrib.auth.models import User
import json


class UploadHistory(models.Model):
    """Tracks upload sessions - keeps only last 5"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    total_records = models.IntegerField(default=0)
    summary_json = models.TextField(default='{}')
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name_plural = 'Upload Histories'
    
    def __str__(self):
        return f"{self.filename} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def summary(self):
        return json.loads(self.summary_json)
    
    @summary.setter
    def summary(self, value):
        self.summary_json = json.dumps(value)
    
    @classmethod
    def cleanup_old_uploads(cls, user=None, max_count=5):
        """Keep only the last max_count uploads per user"""
        if user:
            uploads = cls.objects.filter(user=user)
        else:
            uploads = cls.objects.filter(user__isnull=True)
        
        if uploads.count() > max_count:
            # Get IDs to keep
            keep_ids = uploads.order_by('-uploaded_at')[:max_count].values_list('id', flat=True)
            # Delete older ones and their equipment
            to_delete = uploads.exclude(id__in=list(keep_ids))
            Equipment.objects.filter(upload_session__in=to_delete).delete()
            to_delete.delete()


class Equipment(models.Model):
    """Stores individual equipment records"""
    EQUIPMENT_TYPES = [
        ('Pump', 'Pump'),
        ('Compressor', 'Compressor'),
        ('Valve', 'Valve'),
        ('HeatExchanger', 'Heat Exchanger'),
        ('Reactor', 'Reactor'),
        ('Condenser', 'Condenser'),
    ]
    
    upload_session = models.ForeignKey(
        UploadHistory, 
        on_delete=models.CASCADE, 
        related_name='equipment_list'
    )
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=50)
    flowrate = models.FloatField()
    pressure = models.FloatField()
    temperature = models.FloatField()
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Equipment'
    
    def __str__(self):
        return f"{self.name} ({self.type})"
