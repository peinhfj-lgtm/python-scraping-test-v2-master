import re
from datetime import date, timedelta
import pytest
from second_part.src import AccessWebsite, task2_http_request, get_first_day_of_last_week_in_month, CacheDecorator
from second_part.src import http_request


def test_access_website():
    website = AccessWebsite()
    website.login(username="admin", password="admin")
    assert website.access_website() == "Success"
    website2 = AccessWebsite()
    website2.login(username="test", password="test")
    with pytest.raises(Exception):
        website2.access_website()

def test_http_request_success():
    url = 'https://europe-west1-dataimpact-preproduction.cloudfunctions.net/recruitement_test_requests?task=1'
    success, req_data = http_request(url)
    assert success is True, f"Expected request to succeed, but got: {req_data}"
    assert isinstance(req_data, dict), f"Expected dict, got: {type(req_data)}"

def test2_http_request_success():
    print(task2_http_request.__doc__)

def test3_get_first_day_of_last_week_in_month():
    result = get_first_day_of_last_week_in_month()
    print(result)
    # 1. Verify the format is yyyy-mm/d
    assert re.match(r"^\d{4}-\d{2}/\d{1,2}$", result), f"Unexpected format: {result}"

    # 2. Parse it back into a date object
    year, rest = result.split("-")
    month, day = rest.split("/")
    d = date(int(year), int(month), int(day))

    # 3. Verify that it is a Monday
    assert d.weekday() == 0, f"{result} is not a Monday"

    # 4. Verify that it is the last week of the month
    next_week = d + timedelta(days=7)
    assert next_week.month != d.month, f"{result} is not in the last week of the month"


def test4_cache_single_arg():
    """同一个参数第二次调用应该命中缓存"""
    call_count = 0

    @CacheDecorator()
    def add_one(x):
        nonlocal call_count
        call_count += 1
        return x + 1

    assert add_one(1) == 2
    assert add_one(1) == 2
    assert call_count == 1  # 只调用了一次

def test4_cache_different_args():
    """不同参数应该分别缓存"""

    @CacheDecorator()
    def square(x):
        return x * x

    assert square(2) == 4
    assert square(3) == 9
    assert square(2) == 4
    assert square(3) == 9

def test4_cache_multiple_args():
    """多个参数：这个测试会失败，因为只用了 a[0] 做键"""

    @CacheDecorator()
    def add(x, y):
        return x + y

    assert add(1, 2) == 3
    assert add(1, 3) == 4  # 会失败：a[0] 都是 1，命中错误缓存

def test4_cache_keyword_args():
    """关键字参数：这个测试会失败，因为 a 为空元组"""

    @CacheDecorator()
    def greet(name):
        return f"Hello {name}"

    assert greet(name="Alice") == "Hello Alice"  # 会失败：IndexError

def test5_access_without_login():
    site = AccessWebsite()
    with pytest.raises(Exception):
        site.access_website()


def test5_access_after_login():
    site = AccessWebsite()
    site.login("admin", "admin")
    assert site.access_website() == "Success"