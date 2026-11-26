from django.db import models
from django.contrib.auth.models import User

class Employee(models.Model):
    """Employee information model (Main source for authentication and email delivery)"""
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        verbose_name="System User"
    )
    personnel_id = models.CharField(
        max_length=20, 
        unique=True, 
        verbose_name="Personnel ID",
        help_text="Unique personnel ID of the employee"
    )
    email = models.EmailField(
        blank=True, 
        verbose_name="Organizational Email", 
        help_text="Verification code will be sent to this email."
    )
    full_name = models.CharField(
        max_length=150, 
        blank=True, 
        verbose_name="Full Name"
    )
    department = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="Department"
    )
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        verbose_name="Phone Number",
        help_text="Mobile number for OTP (if applicable)"
    )
    is_active = models.BooleanField(
        default=True, 
        verbose_name="Active",
        help_text="If deactivated, the employee cannot log in."
    )
    otp_code = models.CharField(
        max_length=6, 
        blank=True, 
        null=True, 
        verbose_name="OTP Code"
    )
    otp_created_at = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="OTP Created At"
    )

    class Meta:
        verbose_name = "Employee"
        verbose_name_plural = "Employees"
        ordering = ['personnel_id']

    def __str__(self):
        return f"{self.personnel_id} - {self.full_name}"


class Signature(models.Model):
    """Employee Signature model"""
    employee = models.OneToOneField(
        Employee, 
        on_delete=models.CASCADE, 
        related_name='signature',
        verbose_name="Signing Employee"
    )
    signature_image = models.TextField(
        blank=True, 
        verbose_name="Signature Image",
        help_text="Signature image stored as Base64."
    )
    reason = models.TextField(
        max_length=200, 
        blank=True, 
        verbose_name="Reason for Support (Optional)"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Created At"
    )

    class Meta:
        verbose_name = "Signature"
        verbose_name_plural = "Signatures"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.personnel_id} - {self.created_at}"


class CampaignSettings(models.Model):
    """Campaign Settings (Only one record should exist)"""
    title = models.CharField(
        max_length=200, 
        default='Foolad Employees Request to CEO', 
        verbose_name="Campaign Title"
    )
    request_text = models.TextField(
        default='Request text goes here...', 
        verbose_name="Request Text"
    )
    threshold = models.PositiveIntegerField(
        default=1000, 
        verbose_name="Signature Threshold",
        help_text="Number of signatures required to send the report to the CEO."
    )
    ceo_email = models.EmailField(
        default='ceo@foolad.com', 
        verbose_name="CEO Email"
    )
    is_sent = models.BooleanField(
        default=False, 
        verbose_name="Is Sent?"
    )
    sent_at = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="Sent At"
    )

    class Meta:
        verbose_name = "Campaign Setting"
        verbose_name_plural = "Campaign Settings"

    def __str__(self):
        return self.title