from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Equipment, UploadHistory


class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = ['id', 'name', 'type', 'flowrate', 'pressure', 'temperature']


class UploadHistorySerializer(serializers.ModelSerializer):
    equipment_count = serializers.SerializerMethodField()
    summary = serializers.SerializerMethodField()
    
    class Meta:
        model = UploadHistory
        fields = ['id', 'filename', 'uploaded_at', 'total_records', 'equipment_count', 'summary']
    
    def get_equipment_count(self, obj):
        return obj.equipment_list.count()
    
    def get_summary(self, obj):
        return obj.summary


class UploadHistoryDetailSerializer(UploadHistorySerializer):
    equipment_list = EquipmentSerializer(many=True, read_only=True)
    
    class Meta(UploadHistorySerializer.Meta):
        fields = UploadHistorySerializer.Meta.fields + ['equipment_list']


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']
    
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user


class SummarySerializer(serializers.Serializer):
    total_count = serializers.IntegerField()
    avg_flowrate = serializers.FloatField()
    avg_pressure = serializers.FloatField()
    avg_temperature = serializers.FloatField()
    type_distribution = serializers.DictField()
    min_flowrate = serializers.FloatField()
    max_flowrate = serializers.FloatField()
    min_pressure = serializers.FloatField()
    max_pressure = serializers.FloatField()
    min_temperature = serializers.FloatField()
    max_temperature = serializers.FloatField()
