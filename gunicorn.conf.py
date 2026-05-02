# gunicorn.conf.py
bind = "0.0.0.0:5001"
workers = 2
timeout = 60
graceful_timeout = 10
max_requests = 500
max_requests_jitter = 50
accesslog = "-"
errorlog = "-"
loglevel = "info"


def post_fork(server, worker):
    from db.database import init_db
    init_db()
