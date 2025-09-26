from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import UploadedFile, SentimentRecord

@admin.register(UploadedFile)
class UploadedFileAdmin(admin.ModelAdmin):
    list_display = ('id', 'file', 'processed', 'created_at')
    list_filter = ('processed', 'created_at')
    search_fields = ('file',)
    date_hierarchy = 'created_at'

@admin.register(SentimentRecord)
class SentimentRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'text','uploaded_file', 'method', 'overall_sentiment', 'overall_score')
    list_filter = ('method', 'overall_sentiment', 'created_at')
    search_fields = ('text',)
    date_hierarchy = 'created_at'

