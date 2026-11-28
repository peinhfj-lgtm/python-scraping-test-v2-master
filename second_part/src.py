# Your code here
import requests
import calendar
from datetime import date, timedelta

# task 4
class CacheDecorator:
    """Saves the results of a function according to its parameters"""
    def __init__(self):
        self.cache = {}

    def __call__(self, func):
        def _wrap(*a, **kw):
            if a[0] not in self.cache:
                self.cache[a[0]] = func(*a, **kw)
            return self.cache[a[0]]

        return _wrap

# task 5

class LoginMetaClass(type):
    def __new__(cls, name, bases, attrs):
        # Wrap each method with a login check
        for attr_name, attr_value in attrs.items():
            if callable(attr_value) and not attr_name.startswith("__"):
                # Skip the login method itself, otherwise logging in would be impossible
                if attr_name == "login":
                    continue
                attrs[attr_name] = cls._wrap_with_login_check(attr_value)

        return super().__new__(cls, name, bases, attrs)

    @staticmethod
    def _wrap_with_login_check(func):
        def wrapper(self, *args, **kwargs):
            if not self.logged_in:
                raise Exception("Not logged in")
            return func(self, *args, **kwargs)
        return wrapper


class AccessWebsite(metaclass=LoginMetaClass):
    logged_in = False

    def login(self, username, password):
        if username == "admin" and password == "admin":
            self.logged_in = True

    def access_website(self):
        return "Success"

def http_request(url):
    headers = {
        "Accept": "application/json"
    }
    try:
        response = requests.get(url, headers=headers)
        print("Status:", response.status_code)
        print("Body:", response.text)

    except Exception as e:
        return False, f'ERROR: {e}'

    if response.status_code != 200:
        return False, f"ERROR: status_code={response.status_code}"
    try:
        json_data = response.json()
    except ValueError:
        return False, "ERROR: response is not valid JSON"
    return True, json_data

def task2_http_request():
    '''
    curl -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36" https://europe-west1-dataimpact-preproduction.cloudfunctions.net/recruitement_test_requests?task=2

    The header in the original request triggers the server's risk control.
    Removing or replacing the User-Agent header makes the request work normally.
    In my case, both of these work:
    curl -H "User-Agent: Mozilla/5.0 ..." "https://europe-west1-dataimpact-preproduction.cloudfunctions.net/recruitement_test_requests?task=2"
    curl "https://europe-west1-dataimpact-preproduction.cloudfunctions.net/recruitement_test_requests?task=2"

    '''
    pass

def format_date(func):
    """Decorator that formats the returned date as 'yyyy-mm/d'."""
    def wrapper():
        result = func()
        return f"{result.year}-{result.month:02d}/{result.day}"
    return wrapper

@format_date
def get_first_day_of_last_week_in_month():
    """Return the first day (Monday) of the last week in the current month."""
    today = date.today()

    # Get the last day of the current month
    last_day = date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])

    # Find the most recent Monday on or before the last day
    days_since_monday = last_day.weekday()
    first_day = last_day - timedelta(days=days_since_monday)

    return first_day


if __name__ == "__main__":
    site = AccessWebsite()

    # 未登录，调用 access_website 会抛异常
    try:
        site.access_website()
    except Exception as e:
        print(e)  # "Not logged in"

    # 登录
    site.login("admin", "admin")

    # 登录后可以正常访问
    print(site.access_website())  # "Success"
