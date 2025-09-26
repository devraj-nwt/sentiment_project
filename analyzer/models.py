from django.db import models

class UploadedFile(models.Model):
    file = models.FileField(upload_to='uploads/')
    processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name

class SentimentRecord(models.Model):
    uploaded_file = models.ForeignKey(
        UploadedFile, null=True, blank=True, on_delete=models.CASCADE, related_name="records"
    )
    text = models.TextField(blank=True, null=True)
    method = models.CharField(max_length=50, default="textblob")
    overall_sentiment = models.CharField(max_length=50)
    overall_score = models.FloatField(null=True, blank=True)
    pos_pct = models.FloatField(null=True, blank=True)
    neg_pct = models.FloatField(null=True, blank=True)
    neu_pct = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.overall_sentiment} ({self.method})"
