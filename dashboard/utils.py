
def covert_time_into_seconds(total_time):
    hours, minutes, seconds = map(float, str(total_time).split(':'))
    seconds, milliseconds = map(float, str(seconds).split('.'))
    # Calculate total seconds
    total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000
    return "{:.2f} seconds".format(total_seconds)
