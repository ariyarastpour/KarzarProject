import random
import requests
from django.conf import settings
from django.utils import timezone

# ---------------------------------------------------------
# ۱. لایه ارتباط با منابع انسانی (HR API)
# ---------------------------------------------------------
def fetch_employee_from_hr_api(personnel_id):
    """
    تلاش برای دریافت اطلاعات از API.
    اگر API در دسترس نبود یا کارمند پیدا نشد، از دیتابیس محلی می‌خواند.
    """
    api_url = getattr(settings, 'HR_API_URL', None)
    
    # اگر آدرس API تنظیم شده بود، اول سراغ API می‌رویم
    if api_url:
        try:
            response = requests.get(f"{api_url}/{personnel_id}", timeout=3)
            if response.status_code == 200:
                return response.json()
        except requests.RequestException:
            pass # اگر خطا داد، به سراغ دیتابیس می‌رویم

    # اگر API نبود یا خطا داد، از دیتابیس محلی می‌خوانیم
    from .models import Employee
    employee = Employee.objects.filter(personnel_id=personnel_id, is_active=True).first()
    if employee:
        return {
            'full_name': employee.full_name,
            'department': employee.department,
            'phone': employee.phone_number,
        }
    
    return None


# ---------------------------------------------------------
# ۲. لایه ارسال پیامک (SMS Provider)
# ---------------------------------------------------------
def send_otp_sms(phone_number, otp_code):
    """ارسال پیامک (فعلاً شبیه‌سازی شده در ترمینال)"""
    print("\n" + "="*50)
    print(f"📱 پیامک ارسال شد به: {phone_number}")
    print(f"🔑 کد تأیید شما: {otp_code}")
    print("="*50 + "\n")
    
    # در آینده اینجا کد واقعی ارسال پیامک را قرار می‌دهید
    return True


# ---------------------------------------------------------
# ۳. لایه تولید کد OTP
# ---------------------------------------------------------
def generate_and_store_otp(employee):
    """تولید کد تصادفی، ذخیره در دیتابیس و ارسال از طریق پیامک"""
    otp = str(random.randint(100000, 999999))
    employee.otp_code = otp
    employee.otp_created_at = timezone.now()
    employee.save()
    
    send_otp_sms(employee.phone_number, otp)
    return True