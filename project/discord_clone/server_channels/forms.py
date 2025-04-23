from django import forms
from .models import Channel

class ChannelForm(forms.ModelForm):
    class Meta:
        model = Channel
        fields = ['name', 'description', 'type']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter channel name',
                'autofocus': True,
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter channel description (optional)',
                'rows': 3
            }),
            'type': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        help_texts = {
            'name': 'Channel names cannot contain spaces, special characters, or uppercase letters.',
            'type': 'Text channels are for text-based communication, while voice channels are for voice chat.'
        }
        
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # Convert to lowercase
            name = name.lower()
            
            # Check for spaces
            if ' ' in name:
                raise forms.ValidationError("Channel names cannot contain spaces. Use hyphens or underscores instead.")
            
            # Check for valid characters
            import re
            if not re.match(r'^[a-z0-9_-]+$', name):
                raise forms.ValidationError("Channel names can only contain lowercase letters, numbers, hyphens, and underscores.")
        
        return name 