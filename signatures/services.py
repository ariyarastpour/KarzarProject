from django.core.mail import send_mail
from django.conf import settings
import random
from django.utils import timezone
from django.core.mail import EmailMultiAlternatives
from .models import Signature, CampaignSettings
from django.utils import timezone
import pandas as pd
import io
import base64
from django.core.files.base import ContentFile


def send_otp_email(email_address, otp_code):
    """ارسال کد تأیید از طریق ایمیل (جیمیل)"""
    subject = "کد تأیید سامانه امضای کارکنان فولاد"
    message = f"""
    سلام،
    
    کد تأیید شما برای ورود به سامانه امضا: {otp_code}
    
    این کد تا ۲ دقیقه اعتبار دارد. اگر شما این درخواست را نداده‌اید، از این ایمیل صرف‌نظر کنید.
    """
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email_address],
            fail_silently=False,
        )
        print(f"📧 ایمیل حاوی کد با موفقیت به {email_address} ارسال شد.")
        return True
    except Exception as e:
        print(f"❌ خطا در ارسال ایمیل: {e}")
        return False


def generate_and_store_otp(employee):
    """تولید کد تصادفی، ذخیره در دیتابیس و ارسال از طریق ایمیل"""
    otp = str(random.randint(100000, 999999))
    employee.otp_code = otp
    employee.otp_created_at = timezone.now()
    employee.save()
    
    send_otp_email(employee.email, otp)
    return True

def send_report_to_ceo(campaign):
    """ارسال گزارش خلاصه و فایل اکسل به مدیرعامل"""
    
    all_signatures = Signature.objects.all().select_related('employee')
    total_signatures = all_signatures.count()
    
    data = []
    for sig in all_signatures:
        data.append({
            'Personnel ID': sig.employee.personnel_id,
            'Full Name': sig.employee.full_name,
            'Department': sig.employee.department,
            'Reason': sig.reason,
            'Created At': sig.created_at.strftime('%Y-%m-%d %H:%M')
        })
    
    df = pd.DataFrame(data)
    excel_buffer = io.BytesIO()
    df.to_excel(excel_buffer, index=False, engine='openpyxl')
    excel_buffer.seek(0)
    
    dept_counts = {}
    for sig in all_signatures:
        dept = sig.employee.department or "نامشخص"
        dept_counts[dept] = dept_counts.get(dept, 0) + 1
    
    dept_html = ""
    for dept, count in dept_counts.items():
        dept_html += f"<li>{dept}: {count} امضا</li>"

    html_content = f"""
    <div dir="rtl" style="font-family: Tahoma, sans-serif; max-width: 800px; margin: 0 auto;">
        <div style="background-color: #2563eb; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0;">
            <h2 style="margin: 0;">گزارش رسمی کارزار</h2>
            <p style="margin: 5px 0 0 0;">{campaign.title}</p>
        </div>
        
        <div style="border: 1px solid #e5e7eb; padding: 20px; border-radius: 0 0 8px 8px;">
            <p>جناب آقای مدیرعامل،</p>
            <p>به استحضار می‌رساند، کارزار جمع‌آوری امضا با مشارکت گسترده کارکنان به شرح زیر به پایان رسید.</p>
            
            <h3 style="color: #1e3a8a;">آمار کلی:</h3>
            <ul style="background-color: #f3f4f6; padding: 15px 30px; border-radius: 8px;">
                <li><b>تعداد کل امضاها:</b> {total_signatures} نفر</li>
                <li><b>آستانه تعیین‌شده:</b> {campaign.threshold} نفر</li>
                <li><b>وضعیت:</b> تکمیل شده (فراتر از آستانه)</li>
            </ul>

            <h3 style="color: #1e3a8a;">تفکیک امضاها بر اساس دپارتمان:</h3>
            <ul>{dept_html}</ul>

            <h3 style="color: #1e3a8a;">نمونه‌ای از دلایل حمایت کارکنان:</h3>
            <blockquote style="border-right: 4px solid #2563eb; background: #eff6ff; padding: 10px; margin: 10px 0;">
                {all_signatures.last().reason if all_signatures.last() and all_signatures.last().reason else "بدون توضیح"}
            </blockquote>

            <p style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #e5e7eb; color: #6b7280; font-size: 12px;">
                * لیست کامل و دقیق تمام {total_signatures} امضاکننده به همراه دلایل حمایت، در فایل اکسل ضمیمه شده است.<br>
                * به دلیل حجم بالای اطلاعات، از ضمیمه کردن تمام تصاویر امضا در بدنه ایمیل خودداری شده است. این تصاویر در پنل مدیریت سیستم موجود می‌باشند.
            </p>
        </div>
    </div>
    """

    subject = f"گزارش نهایی کارزار: {campaign.title}"
    from_email = "noreply@foolad.com"
    to_email = [campaign.ceo_email]
    
    msg = EmailMultiAlternatives(subject, "لطفاً ایمیل را در حالت HTML مشاهده کنید.", from_email, to_email)
    msg.attach_alternative(html_content, "text/html")
    
    msg.attach('Signatures_Report.xlsx', excel_buffer.getvalue(), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    try:
        msg.send()
        campaign.is_sent = True
        campaign.sent_at = timezone.now()
        campaign.save()
        print("✅ گزارش با موفقیت به مدیرعامل ارسال شد.")
    except Exception as e:
        print(f"❌ خطا در ارسال ایمیل به مدیرعامل: {e}")