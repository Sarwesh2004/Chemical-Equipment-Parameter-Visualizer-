from django.contrib import admin
from .models import Equipment, UploadHistory


@admin.register(UploadHistory)
class UploadHistoryAdmin(admin.ModelAdmin):
    list_display = ['filename', 'uploaded_at', 'total_records', 'user']
    list_filter = ['uploaded_at', 'user']
    search_fields = ['filename']
    readonly_fields = ['uploaded_at', 'summary_json']


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'flowrate', 'pressure', 'temperature', 'upload_session']
    list_filter = ['type', 'upload_session']
    search_fields = ['name', 'type']
