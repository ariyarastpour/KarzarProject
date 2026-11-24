from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.views.generic import TemplateView, FormView
from django.urls import reverse_lazy

from .models import Signature, CampaignSettings, Employee
from .forms import PersonnelVerificationForm, OTPVerificationForm, SignatureForm
from . import services

# ==========================================
# ۱. صفحه اصلی (Landing)
# ==========================================
class LandingView(TemplateView):
    template_name = 'landing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        campaign, _ = CampaignSettings.objects.get_or_create(id=1)
        total_signatures = Signature.objects.count()
        total_employees = Employee.objects.filter(is_active=True).count()
        
        context.update({
            'campaign': campaign,
            'total_signatures': total_signatures,
            'total_employees': total_employees,
            'participation_rate': round((total_signatures / total_employees * 100), 1) if total_employees else 0,
            'has_signed': Signature.objects.filter(employee__user=self.request.user).exists() if self.request.user.is_authenticated else False,
        })
        return context


# ==========================================
# ۲. صفحه تأیید شماره پرسنلی (Verify)
# ==========================================
class VerifyView(FormView):
    template_name = 'verify.html'
    form_class = PersonnelVerificationForm
    success_url = reverse_lazy('verify_otp')

    def form_valid(self, form):
        personnel_id = form.cleaned_data['personnel_id']
        
        # ۱. جستجو در دیتابیس
        employee = Employee.objects.filter(personnel_id=personnel_id, is_active=True).first()
        
        if not employee:
            # ۲. جستجو در API (اگر در دیتابیس نبود)
            employee_data = services.fetch_employee_from_hr_api(personnel_id)
            if not employee_data:
                form.add_error('personnel_id', 'شماره پرسنلی در سامانه یافت نشد.')
                return self.form_invalid(form)
            
            employee = Employee.objects.create(
                personnel_id=personnel_id,
                full_name=employee_data.get('full_name', ''),
                department=employee_data.get('department', ''),
                phone_number=employee_data.get('phone', '')
            )
        
        # ۳. بررسی شماره موبایل
        if not employee.phone_number:
            form.add_error('personnel_id', 'شماره موبایلی برای این شماره پرسنلی ثبت نشده است.')
            return self.form_invalid(form)
        
        # ۴. ارسال کد
        services.generate_and_store_otp(employee)
        
        messages.success(self.request, 'کد تأیید به شماره همراه شما پیامک شد.')
        self.request.session['pending_personnel_id'] = personnel_id
        return super().form_valid(form)


# ==========================================
# ۳. صفحه تأیید کد OTP (Verify OTP)
# ==========================================
class VerifyOTPView(FormView):
    template_name = 'verify_otp.html'
    form_class = OTPVerificationForm
    success_url = reverse_lazy('sign')

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('pending_personnel_id'):
            return redirect('verify')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        personnel_id = self.request.session.get('pending_personnel_id')
        employee = Employee.objects.filter(personnel_id=personnel_id).first()
        if employee:
            context['phone'] = employee.phone_number
        return context

    def form_valid(self, form):
        entered_otp = form.cleaned_data['otp']
        personnel_id = self.request.session.get('pending_personnel_id')
        employee = Employee.objects.filter(personnel_id=personnel_id).first()
        
        # بررسی کد و انقضا
        if not employee or not employee.otp_code or employee.otp_code != entered_otp:
            form.add_error('otp', 'کد تأیید اشتباه است.')
            return self.form_invalid(form)
            
        if timezone.now() - employee.otp_created_at > timedelta(minutes=2):
            messages.error(self.request, 'کد تأیید منقضی شده است. دوباره تلاش کنید.')
            return redirect('verify')

        # موفقیت
        employee.otp_code = None
        employee.save()

        if not employee.user:
            user, _ = User.objects.get_or_create(username=f"user_{personnel_id}")
            employee.user = user
            employee.save()

        # پاک کردن سشن قبل از لاگین (برای جلوگیری از خطای KeyError)
        if 'pending_personnel_id' in self.request.session:
            del self.request.session['pending_personnel_id']
            
        login(self.request, employee.user)
        messages.success(self.request, f'خوش آمدید {employee.full_name}.')
        return super().form_valid(form)


# ==========================================
# ۴. صفحه امضا (Sign)
# ==========================================
class SignView(LoginRequiredMixin, FormView):
    template_name = 'sign_form.html'
    form_class = SignatureForm
    success_url = reverse_lazy('landing')
    login_url = reverse_lazy('verify')

    def dispatch(self, request, *args, **kwargs):
        self.employee = getattr(request.user, 'employee', None)
        
        if not self.employee:
            messages.error(request, 'اطلاعات کارمندی شما یافت نشد.')
            return redirect('landing')

        if Signature.objects.filter(employee=self.employee).exists():
            messages.warning(request, 'شما قبلاً امضا کرده‌اید.')
            return redirect('landing')
            
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['campaign'] = CampaignSettings.objects.first()
        return context

    def form_valid(self, form):
        reason = form.cleaned_data['reason']
        signature_data = form.cleaned_data['signature_data']

        if not signature_data:
            form.add_error(None, 'لطفاً امضای خود را رسم کنید.')
            return self.form_invalid(form)

        Signature.objects.create(
            employee=self.employee,
            reason=reason,
            signature_image=signature_data
        )
        messages.success(self.request, 'امضای شما با موفقیت ثبت شد. از مشارکت شما سپاسگزاریم.')
        return super().form_valid(form)