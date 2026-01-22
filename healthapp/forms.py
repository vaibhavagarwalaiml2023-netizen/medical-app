"""
Django Forms for Health Application
"""

from django import forms
from .models import HealthProfile, Questionnaire


class HealthProfileForm(forms.ModelForm):
    """Form for creating/editing health profile"""
    
    class Meta:
        model = HealthProfile
        fields = [
            'condition_type', 'heart_stage', 'heart_subtype', 
            'cancer_type', 'cancer_stage', 'current_symptoms',
            'medication_list', 'blood_pressure', 'weight_kg',
            'height_cm', 'allergies'
        ]
        widgets = {
            'condition_type': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'heart_stage': forms.Select(attrs={
                'class': 'form-control',
            }),
            'heart_subtype': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Coronary Artery Disease'
            }),
            'cancer_type': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Breast, Lung, Colon'
            }),
            'cancer_stage': forms.Select(attrs={
                'class': 'form-control',
            }),
            'current_symptoms': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your current symptoms...'
            }),
            'medication_list': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List your current medications'
            }),
            'blood_pressure': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 120/80'
            }),
            'weight_kg': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Weight in kg',
                'step': 0.1
            }),
            'height_cm': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Height in cm'
            }),
            'allergies': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any allergies?'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make some fields optional based on condition
        self.fields['heart_stage'].required = False
        self.fields['heart_subtype'].required = False
        self.fields['cancer_type'].required = False
        self.fields['cancer_stage'].required = False


class QuestionnaireForm(forms.ModelForm):
    """Multi-step questionnaire form"""
    
    class Meta:
        model = Questionnaire
        fields = [
            'vegetarian', 'allergic_foods', 'disliked_foods',
            'exercise_frequency', 'sleep_hours', 'stress_level',
            'digestive_issues', 'sleep_quality', 'medication_side_effects'
        ]
        widgets = {
            'vegetarian': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'allergic_foods': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'List any food allergies...'
            }),
            'disliked_foods': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Foods you dislike or cannot eat...'
            }),
            'exercise_frequency': forms.Select(attrs={
                'class': 'form-control'
            }),
            'sleep_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 24,
                'placeholder': 'Average hours of sleep per night'
            }),
            'stress_level': forms.NumberInput(attrs={
                'class': 'form-control',
                'type': 'range',
                'min': 1,
                'max': 10,
                'value': 5
            }),
            'digestive_issues': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any digestive issues?'
            }),
            'sleep_quality': forms.Select(attrs={
                'class': 'form-control'
            }),
            'medication_side_effects': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any side effects from current medications?'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                if 'class' in field.widget.attrs:
                    field.widget.attrs['class'] += ' form-control'
                else:
                    field.widget.attrs['class'] = 'form-control'
