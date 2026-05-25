from datetime import datetime


def format_time(time_data: datetime):
    if not time_data:
        return None
    return time_data.strftime("%Y-%m-%d %H:%M:%S")
