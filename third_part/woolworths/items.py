import scrapy

class WoolworthsItem(scrapy.Item):
    product_name = scrapy.Field()
    breadcrumb = scrapy.Field()