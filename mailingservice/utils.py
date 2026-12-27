def is_manager(user):
    """Менеджеры"""
    return user.groups.filter(name="Менеджеры").exists()