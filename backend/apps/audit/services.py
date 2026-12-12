import contextlib

from .models import AuditLog


def client_ip(request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_action(request, action: str, target: str = "", detail: dict | None = None):
    """Enregistre une opération dans le journal d'audit.

    Ne lève jamais d'exception : l'audit ne doit pas casser l'opération métier.
    """
    with contextlib.suppress(Exception):
        AuditLog.objects.create(
            actor=request.user if request.user.is_authenticated else None,
            action=action,
            target=str(target)[:255],
            detail=detail or {},
            ip_address=client_ip(request),
        )


def log_login(request, email: str, success: bool):
    log_action(
        request,
        "auth.login" if success else "auth.login_failed",
        email,
        {} if success else {"reason": "invalid_credentials"},
    )
