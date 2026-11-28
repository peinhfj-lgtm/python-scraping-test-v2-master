import json
from urllib.parse import urlparse

import scrapy
from items import WoolworthsItem


class IcedTeaSpider(scrapy.Spider):
    name = "iced_tea"
    start_urls = [
        "https://www.woolworths.com.au/shop/browse/drinks/cordials-juices-iced-teas/iced-teas"
    ]

    def start_requests(self):
        self.logger.info("开始启动抓取")
        for url in self.start_urls:
            self.logger.info("提交请求: %s", url)
            yield scrapy.Request(url, dont_filter=True)

    def parse(self, response):
        self.logger.info("收到响应: status=%s, bytes=%s", response.status, len(response.body))
        page_breadcrumb = response.css(
            "ol[class*='breadcrumb'] li *::text, ol[class*='breadcrumb'] li::text"
        ).getall()
        page_breadcrumb = [text.strip() for text in page_breadcrumb if text.strip()]
        self.logger.info("页面初始 BREADCRUMB: %s", page_breadcrumb)

        yield scrapy.Request(
            "https://www.woolworths.com.au/apis/ui/PiesCategoriesWithSpecials",
            headers={
                "Accept": "application/json, text/plain, */*",
                "Referer": response.url,
            },
            callback=self.parse_categories,
            meta={"page_breadcrumb": page_breadcrumb},
            dont_filter=True,
        )

    def parse_categories(self, response):
        self.logger.info(
            "分类树响应: status=%s, bytes=%s", response.status, len(response.body)
        )
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            self.logger.error("分类树接口不是有效 JSON: %s", response.text[:300])
            return

        url_parts = urlparse(self.start_urls[0]).path.strip("/").split("/")
        self.logger.info(
            "url_parts: %s", url_parts
        )
        try:
            browse_index = url_parts.index("browse")
        except ValueError:
            self.logger.error("URL 中找不到 browse 路径: %s", self.start_urls[0])
            return
        category_slugs = url_parts[browse_index + 1 :]

        category_path = self.find_category_path(
            data.get("Categories", []), category_slugs
        )
        if not category_path:
            self.logger.error("分类树中找不到路径: %s", category_slugs)
            return

        breadcrumb = list(response.meta["page_breadcrumb"])
        for category in category_path:
            name = category.get("Description", "").strip()
            if name and name not in breadcrumb:
                breadcrumb.append(name)
        self.logger.info("完整 BREADCRUMB: %s", breadcrumb)

        category_id = category_path[-1]["NodeId"]

        page_url = self.start_urls[0]
        page_path = page_url.replace("https://www.woolworths.com.au", "")
        payload = {
            "CategoryId": category_id,
            "PageNumber": 1,
            "PageSize": 36,
            "SortType": "TraderRelevance",
            "FormatObject": "{}",
            "IsSpecial": False,
            "IsBundle": False,
            "Filters": [],
            "Token": "",
            "SampledResults": False,
            "Url": page_path,
            "Location": page_path,
        }
        yield scrapy.Request(
            "https://www.woolworths.com.au/apis/ui/browse/category",
            method="POST",
            body=json.dumps(payload).encode("utf-8"),
            headers={
                "Accept": "application/json, text/plain, */*",
                "Content-Type": "application/json",
                "Origin": "https://www.woolworths.com.au",
                "Referer": page_url,
            },
            callback=self.parse_products,
            meta={"breadcrumb": breadcrumb},
            dont_filter=True,
        )

    def find_category_path(self, categories, slugs):
        """Return category nodes matching the URL path, including parents."""
        if not slugs:
            return []

        for category in categories:
            if category.get("UrlFriendlyName") != slugs[0]:
                continue
            if len(slugs) == 1:
                return [category]
            child_path = self.find_category_path(
                category.get("Children", []), slugs[1:]
            )
            if child_path:
                return [category, *child_path]
        return None

    def parse_products(self, response):
        self.logger.info("商品接口响应: status=%s, bytes=%s", response.status, len(response.body))
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            self.logger.error("商品接口不是有效 JSON: %s", response.text[:300])
            return

        products = [
            product
            for bundle in data.get("Bundles", [])
            for product in bundle.get("Products", [])
        ]
        self.logger.info("PRODUCT COUNT: %s", len(products))
        breadcrumb = response.meta["breadcrumb"]
        for product in products:
            product_name = product.get("DisplayName") or product.get("Name")
            if product_name:
                yield WoolworthsItem(
                    product_name=product_name.strip(),
                    breadcrumb=breadcrumb,
                )

