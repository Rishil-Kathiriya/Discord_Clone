#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'discord_clone.settings')
    
    # Use ASGI application for runserver to support WebSockets
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    
    # Override runserver command to use ASGI
    if 'runserver' in sys.argv:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'discord_clone.settings')
        from django.core.management.commands.runserver import Command as RunserverCommand
        
        # Patch the ASGI application
        original_inner_run = RunserverCommand.inner_run
        
        def inner_run(self, *args, **options):
            # Import ASGI app to trigger WebSocket routing
            from discord_clone.asgi import application
            return original_inner_run(self, *args, **options)
        
        RunserverCommand.inner_run = inner_run
    
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()