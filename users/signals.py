# pipelines.py


def set_account_verified(strategy, details, user=None, *args, **kwargs):
    if user is not None:
        user.email_verified = True
        user.save()


def set_user_name(strategy, details, user=None, is_new=False, *args, **kwargs):
    # Check if the user is newly created
    if is_new:
        # Extract the desired information from the details or strategy
        # For example, you might extract the username from the social provider
        username = details.get("username") or kwargs.get("username")

        # Set the user_name field
        if username:
            user.user_name = username
            user.save()
