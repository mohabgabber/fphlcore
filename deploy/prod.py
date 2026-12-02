wsgi_app = "fphlcore.wsgi:application"
workers = 1
threads = 4
bind = "0.0.0.0:8000"
capture_output = True
daemon = False
