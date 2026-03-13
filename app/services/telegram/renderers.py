def user_profile_text(user) -> str:
    return (
        f"💳 Hisobingiz\n\n"
        f"Balans: {user.balance}\n"
        f"Ovozlar: {user.votes_count}\n"
        f"Referallar: {user.referrals_count}"
    )
