# Define here the models for your spider middleware
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/spider-middleware.html

from scrapy import signals
from curl_cffi import requests as curl_requests
from scrapy.http import HtmlResponse
from curl_cffi.requests.exceptions import RequestException
try:
    from curl_cffi.const import CurlHttpVersion
except ImportError:
    CurlHttpVersion = None

# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

class CurlCffiMiddleware:
    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls()
        middleware.crawler = crawler
        middleware.session = curl_requests.Session(impersonate="chrome120")
        return middleware

    def process_request(self, request, spider=None):
        """Fetch the page with a browser-like TLS fingerprint.

        Returning a Response here stops Scrapy's normal downloader (and the
        Playwright download handler) from making a second request.
        """
        headers = {
            key.decode("latin-1"): value[0].decode("latin-1")
            for key, value in request.headers.items()
        }

        try:
            kwargs = {"headers": headers, "timeout": 30}
            if CurlHttpVersion is not None:
                kwargs["http_version"] = CurlHttpVersion.V1_1
            r = self.session.request(
                request.method,
                request.url,
                data=request.body or None,
                **kwargs,
            )
        except RequestException as exc:
            self.crawler.spider.logger.error(
                "curl_cffi request failed: %s", exc
            )
            raise

        return HtmlResponse(
            url=request.url,
            status=r.status_code,
            body=r.content,
            encoding=r.encoding or "utf-8",
            # curl_cffi has already decoded compressed response bodies. Do not
            # forward compression headers or Scrapy will attempt to decode
            # them a second time.
            headers={
                key.encode("latin-1"): [value.encode("latin-1")]
                for key, value in r.headers.items()
                if key.lower() not in {"content-encoding", "content-length"}
            },
            request=request,
        )

class WoolworthsSpiderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the spider middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_spider_input(self, response, spider):
        # Called for each response that goes through the spider
        # middleware and into the spider.

        # Should return None or raise an exception.
        return None

    def process_spider_output(self, response, result, spider):
        # Called with the results returned from the Spider, after
        # it has processed the response.

        # Must return an iterable of Request, or item objects.
        for i in result:
            yield i

    def process_spider_exception(self, response, exception, spider):
        # Called when a spider or process_spider_input() method
        # (from other spider middleware) raises an exception.

        # Should return either None or an iterable of Request or item objects.
        pass

    async def process_start(self, start):
        # Called with an async iterator over the spider start() method or the
        # matching method of an earlier spider middleware.
        async for item_or_request in start:
            yield item_or_request

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)


class WoolworthsDownloaderMiddleware:
    # Not all methods need to be defined. If a method is not defined,
    # scrapy acts as if the downloader middleware does not modify the
    # passed objects.

    @classmethod
    def from_crawler(cls, crawler):
        # This method is used by Scrapy to create your spiders.
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def process_request(self, request, spider):
        # Called for each request that goes through the downloader
        # middleware.

        # Must either:
        # - return None: continue processing this request
        # - or return a Response object
        # - or return a Request object
        # - or raise IgnoreRequest: process_exception() methods of
        #   installed downloader middleware will be called
        return None

    def process_response(self, request, response, spider):
        # Called with the response returned from the downloader.

        # Must either;
        # - return a Response object
        # - return a Request object
        # - or raise IgnoreRequest
        return response

    def process_exception(self, request, exception, spider):
        # Called when a download handler or a process_request()
        # (from other downloader middleware) raises an exception.

        # Must either:
        # - return None: continue processing this exception
        # - return a Response object: stops process_exception() chain
        # - return a Request object: stops process_exception() chain
        pass

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s" % spider.name)




