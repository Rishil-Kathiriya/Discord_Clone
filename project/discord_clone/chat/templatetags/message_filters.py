import re
from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter(name='format_message')
def format_message(value):
    """
    Format message content with markdown-like syntax:
    - **text** for bold
    - *text* for italic
    - ```code``` for code blocks
    - • for bullet points
    """
    if not value:
        return ''
    
    # Escape HTML to prevent XSS
    text = escape(value)
    
    # Replace newlines with <br>
    text = text.replace('\n', '<br>')
    
    # Format code blocks (```)
    code_pattern = r'```(.*?)```'
    text = re.sub(code_pattern, r'<pre class="code-block">\1</pre>', text, flags=re.DOTALL)
    
    # Format bold text (**)
    bold_pattern = r'\*\*(.*?)\*\*'
    text = re.sub(bold_pattern, r'<strong>\1</strong>', text)
    
    # Format italic text (*)
    italic_pattern = r'\*(.*?)\*'
    text = re.sub(italic_pattern, r'<em>\1</em>', text)
    
    # Format bullet points
    bullet_pattern = r'^• (.*)$'
    
    # Process each line
    lines = text.split('<br>')
    formatted_lines = []
    in_list = False
    
    for line in lines:
        bullet_match = re.match(bullet_pattern, line)
        if bullet_match:
            if not in_list:
                formatted_lines.append('<ul class="bullet-list">')
                in_list = True
            formatted_lines.append(f'<li>{bullet_match.group(1)}</li>')
        else:
            if in_list:
                formatted_lines.append('</ul>')
                in_list = False
            formatted_lines.append(line)
    
    if in_list:
        formatted_lines.append('</ul>')
    
    # Join lines back together
    text = ''.join(formatted_lines)
    
    return mark_safe(text) 