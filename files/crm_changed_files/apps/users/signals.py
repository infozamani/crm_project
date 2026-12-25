"""مجوزها از Group می‌آیند؛ پس با هر تغییر نقش، گروه کاربر هم باید همگام شود."""
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Role, User


def sync_role_group(user):
    group, _ = Group.objects.get_or_create(name=Role(user.role).label)
    old = user.groups.filter(name__in=Role.labels).exclude(pk=group.pk)
    user.groups.remove(*old)
    user.groups.add(group)


@receiver(post_save, sender=User)
def on_user_saved(sender, instance, raw=False, update_fields=None, **kwargs):
    if raw or (update_fields and 'role' not in update_fields):
        return
    sync_role_group(instance)
