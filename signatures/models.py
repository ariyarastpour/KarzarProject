from django.db import models
from django.contrib.auth.models import User

class Employee(models.Model):
    """مدل اطلاعات کارکنان (منبع اصلی برای احراز هویت و ارسال پیامک)"""
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        verbose_name="کاربر سیستم"
    )
    personnel_id = models.CharField(
        max_length=20, 
        unique=True, 
        verbose_name="شماره پرسنلی",
        help_text="شماره پرسنلی منحصر به فرد کارمند"
    )
    full_name = models.CharField(
        max_length=150, 
        blank=True, 
        verbose_name="نام و نام خانوادگی"
    )
    department = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name="دپارتمان / قسمت شغلی"
    )
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        verbose_name="شماره تلفن همراه",
        help_text="شماره موبایلی که کد تأیید (OTP) به آن ارسال می‌شود"
    )
    is_active = models.BooleanField(
        default=True, 
        verbose_name="فعال",
        help_text="اگر غیرفعال شود، کارمند نمی‌تواند وارد سیستم شود."
    )
    otp_code = models.CharField(
        max_length=6, 
        blank=True, 
        null=True, 
        verbose_name="کد موقت پیامک (OTP)"
    )
    otp_created_at = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="زمان تولید کد تأیید"
    )

    class Meta:
        verbose_name = "کارمند"
        verbose_name_plural = "لیست کارکنان"
        ordering = ['personnel_id']

    def __str__(self):
        return f"{self.personnel_id} - {self.full_name}"


class Signature(models.Model):
    """مدل ثبت امضاهای کارکنان"""
    employee = models.OneToOneField(
        Employee, 
        on_delete=models.CASCADE, 
        related_name='signature',
        verbose_name="کارمند امضاکننده"
    )
    signature_image = models.TextField(
        blank=True, 
        verbose_name="تصویر امضا",
        help_text="تصویر امضا به صورت Base64 ذخیره می‌شود."
    )
    reason = models.TextField(
        max_length=200, 
        blank=True, 
        verbose_name="دلیل حمایت (اختیاری)"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="زمان ثبت امضا"
    )

    class Meta:
        verbose_name = "امضا"
        verbose_name_plural = "امضاهای ثبت‌شده"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.personnel_id} - {self.created_at}"


class CampaignSettings(models.Model):
    """تنظیمات کلی کارزار (فقط یک رکورد در دیتابیس وجود دارد)"""
    title = models.CharField(
        max_length=200, 
        default='درخواست کارکنان فولاد از مدیرعامل', 
        verbose_name="عنوان درخواست"
    )
    request_text = models.TextField(
        default='متن درخواست اینجا قرار می‌گیرد...', 
        verbose_name="متن کامل درخواست"
    )
    threshold = models.PositiveIntegerField(
        default=1000, 
        verbose_name="آستانه امضا",
        help_text="تعداد امضایی که پس از رسیدن به آن، گزارش برای مدیرعامل ارسال می‌شود."
    )
    ceo_email = models.EmailField(
        default='ceo@foolad.com', 
        verbose_name="ایمیل مدیرعامل"
    )
    is_sent = models.BooleanField(
        default=False, 
        verbose_name="گزارش ارسال شده است؟"
    )
    sent_at = models.DateTimeField(
        null=True, 
        blank=True, 
        verbose_name="زمان ارسال گزارش"
    )

    class Meta:
        verbose_name = "تنظیمات کارزار"
        verbose_name_plural = "تنظیمات کارزار"

    def __str__(self):
        return self.title