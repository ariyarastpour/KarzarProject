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



class VerifyView(FormView):
    template_name = 'verify.html'
    form_class = PersonnelVerificationForm
    success_url = reverse_lazy('verify_otp')

    def form_valid(self, form):
        personnel_id = form.cleaned_data['personnel_id']
        
        employee_data = services.fetch_employee_from_hr_api(personnel_id)
        
        if not employee_data:
            form.add_error('personnel_id', 'شماره پرسنلی در سامانه منابع انسانی یافت نشد.')
            return self.form_invalid(form)
        
        employee, _ = Employee.objects.get_or_create(
            personnel_id=personnel_id,
            defaults={
                'full_name': employee_data['full_name'],
                'department': employee_data['department'],
                'phone_number': employee_data['phone']
            }
        )
        
        services.generate_and_store_otp(employee)
        
        messages.success(self.request, 'کد تأیید به شماره همراه شما پیامک شد.')
        self.request.session['pending_personnel_id'] = personnel_id
        return super().form_valid(form)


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
        context['phone'] = Employee.objects.get(personnel_id=self.request.session['pending_personnel_id']).phone_number
        return context

    def form_valid(self, form):
        entered_otp = form.cleaned_data['otp']
        personnel_id = self.request.session['pending_personnel_id']
        employee = Employee.objects.filter(personnel_id=personnel_id).first()
        
        if not employee.otp_code or employee.otp_code != entered_otp:
            form.add_error('otp', 'کد تأیید اشتباه است.')
            return self.form_invalid(form)
            
        if timezone.now() - employee.otp_created_at > timedelta(minutes=3):
            messages.error(self.request, 'کد تأیید منقضی شده است. دوباره تلاش کنید.')
            return redirect('verify')

        employee.otp_code = None
        employee.save()

        if not employee.user:
            user, _ = User.objects.get_or_create(username=f"user_{personnel_id}")
            employee.user = user
            employee.save()

        login(self.request, employee.user)
        del self.request.session['pending_personnel_id']
        messages.success(self.request, f'خوش آمدید {employee.full_name}.')
        return super().form_valid(form)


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