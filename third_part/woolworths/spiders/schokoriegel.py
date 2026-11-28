import scrapy

from items import WoolworthsItem


class SchokoriegelSpider(scrapy.Spider):
    name = "schokoriegel"
    allowed_domains = ["edeka24.de", "www.edeka24.de"]
    start_urls = [
        "https://www.edeka24.de/Lebensmittel/Suess-Salzig/Schokoriegel/"
    ]

    async def start(self):
        self.logger.info("开始抓取 Schokoriegel")

        for url in self.start_urls:
            self.logger.info("提交请求: %s", url)
            breakpoint()
            yield scrapy.Request(
                url,
                callback=self.parse,
                dont_filter=True,
            )

    def parse(self, response):
        self.logger.info(
            "收到响应: status=%s, bytes=%s", response.status, len(response.body)
        )

        breadcrumb = response.css(".breadcrumb li a::text").getall()
        breadcrumb = [text.strip() for text in breadcrumb if text.strip()]
        self.logger.info("BREADCRUMB: %s", breadcrumb)

        products = response.css("ul.product-list li .product-item")
        self.logger.info("PRODUCT COUNT: %s", len(products))

        for product in products:
            name = product.css("a.title::attr(title)").get()
            if not name:
                name = product.css("a.title::text").get()
            if name:
                yield WoolworthsItem(
                    product_name=" ".join(name.split()),
                    breadcrumb=breadcrumb,
                )

        next_page = response.css(
            ".pagination a[rel='next']::attr(href), "
            ".pagination a.next::attr(href)"
        ).get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

