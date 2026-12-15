"""Permissions par rôle et filtrage des querysets par domaine.

Rôles (cf. cahier des charges §4) :
- super_admin    : contrôle complet
- admin          : gestion des domaines, comptes et utilisateurs
- domain_manager : administration limitée aux domaines qui lui sont assignés
                   (DomainAssignment), en lecture seule sur les domaines
- user           : accès à sa propre boîte mail uniquement
"""

from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.users.models import DomainAssignment, PlatformUser

Role = PlatformUser.Role
FULL_ACCESS_ROLES = {Role.SUPER_ADMIN, Role.ADMIN}
STAFF_ROLES = FULL_ACCESS_ROLES | {Role.DOMAIN_MANAGER}


def is_full_access(user) -> bool:
    # Un superutilisateur Django (createsuperuser) a accès complet même si
    # son champ `role` n'a pas été positionné.
    return user.is_authenticated and (
        user.is_superuser or user.role in FULL_ACCESS_ROLES
    )


def is_staff(user) -> bool:
    return user.is_authenticated and (
        user.is_superuser or user.role in STAFF_ROLES
    )


def assigned_domain_ids(user):
    """IDs des domaines gérés par un domain_manager."""
    return DomainAssignment.objects.filter(user=user).values_list(
        "domain_id", flat=True
    )


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == Role.SUPER_ADMIN


class IsPlatformAdmin(BasePermission):
    """super_admin et admin : administration complète."""

    def has_permission(self, request, view):
        return is_full_access(request.user)


class IsStaffRole(BasePermission):
    """Tout rôle d'administration (inclut domain_manager)."""

    def has_permission(self, request, view):
        return is_staff(request.user)


class IsStaffOrReadOnlyOwner(BasePermission):
    """Staff : accès complet (filtré par queryset). Utilisateur simple :
    lecture seule — le queryset limité aux objets lui appartenant fait le reste.
    """

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_staff(request.user)


# --- Filtrage des querysets --------------------------------------------------


def scope_domains(user):
    from apps.domains.models import Domain

    if is_full_access(user):
        return Domain.objects.all()
    if user.role == Role.DOMAIN_MANAGER:
        return Domain.objects.filter(id__in=assigned_domain_ids(user))
    return Domain.objects.none()


def scope_mailboxes(user):
    from apps.mailboxes.models import Mailbox

    if is_full_access(user):
        return Mailbox.objects.all()
    if user.role == Role.DOMAIN_MANAGER:
        return Mailbox.objects.filter(domain_id__in=assigned_domain_ids(user))
    return Mailbox.objects.filter(owner=user)


def scope_aliases(user):
    from apps.aliases.models import Alias

    if is_full_access(user):
        return Alias.objects.all()
    if user.role == Role.DOMAIN_MANAGER:
        return Alias.objects.filter(
            mailbox__domain_id__in=assigned_domain_ids(user)
        )
    return Alias.objects.filter(mailbox__owner=user)


def check_domain_write(user, domain_id) -> bool:
    """Un domain_manager ne peut écrire que dans ses domaines assignés."""
    if is_full_access(user):
        return True
    return DomainAssignment.objects.filter(
        user=user, domain_id=domain_id
    ).exists()
