from django import forms
from django.core.exceptions import ValidationError
from datetime import date
from .models import LeaveRequest


class LeaveApplyForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']
        widgets = {
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        # Validation 1: Start date must be before or equal to end date
        if start_date and end_date and start_date > end_date:
            raise ValidationError("Start date cannot be after the end date.")

        # Validation 2: Start date cannot be in the past (optional, but common)
        if start_date and start_date < date.today():
            # Add the error to the specific field for better display
            self.add_error('start_date', "Leave start date cannot be in the past.")

        return cleaned_data