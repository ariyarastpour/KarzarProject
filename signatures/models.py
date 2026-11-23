from django.db import models
from django.contrib.auth.models import User

class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    personnel_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=150, blank=True)
    department = models.CharField(max_length=100, blank=True)
    phone_number = models.CharField(max_length=15, blank=True)
    is_active = models.BooleanField(default=True)
    otp_code = models.CharField(max_length=6, blank=True, null=True, verbose_name="کد موقت پیامک")
    otp_created_at = models.DateTimeField(null=True, blank=True)


    def __str__(self):
        return f"{self.personnel_id} - {self.full_name}"

class Signature(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='signature')
    signature_image = models.TextField(blank=True)
    reason = models.TextField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.personnel_id} - {self.created_at}"


class CampaignSettings(models.Model):
    title = models.CharField(max_length=200, default='درخواست کارکنان فولاد از مدیرعامل')
    request_text = models.TextField(default='متن درخواست اینجا قرار می‌گیرد...')
    threshold = models.PositiveIntegerField(default=1000)
    ceo_email = models.EmailField(default='ceo@foolad.com')
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title