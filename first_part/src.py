# Your code here
import re


def find_longest_recurrent_substring(words_list):
    # Validate input type and length
    if not isinstance(words_list, list) or len(words_list) < 2:
        return ''

    longest_recurrent_substring = ''

    # Compare every pair of words
    for i in range(len(words_list)):
        for j in range(i + 1, len(words_list)):
            word1, word2 = words_list[i], words_list[j]
            # Find the longest common substring between word1 and word2
            for start in range(len(word1)):
                for end in range(start + 1, len(word1) + 1):
                    sub = word1[start:end]
                    if sub in word2 and len(sub) > len(longest_recurrent_substring):
                        longest_recurrent_substring = sub

    return longest_recurrent_substring

def parse_nutritional_values(text):
    # 找到第一个冒号，把标题部分丢掉
    first_colon = text.find(":")
    if first_colon == -1:
        return {}
    content = text[first_colon + 1:].strip()
    result = {}

    # 匹配模式：名称（冒号左边） + 冒号 + 值（数字开头，带单位）
    # 名称可以包含字母、数字、括号、逗号、空格、短横、撇号
    # 值以数字开头，后面跟单位（UI、mg、g、%）
    pattern = r'([A-Za-zÀ-ÿ0-9\s\(\)\,\.\-\'\u2019]+?)\s*:\s*(\d+[.,]?\d*\s*(?:UI|mg|g|%))'

    for match in re.finditer(pattern, content):
        name = match.group(1).strip()
        value = match.group(2).strip()
        # 清理开头残留的分隔符
        name = re.sub(r'^[\s,\.\-\u2013]+', '', name)
        result[name] = value

    return result

def is_grandma_list(lst):
    nested_numbers = set()

    # 递归收集所有嵌套列表里的数字
    def collect_numbers(sub_lst):
        for item_ in sub_lst:
            if isinstance(item_, list):
                collect_numbers(item_)          # 继续递归
            elif isinstance(item_, (int, float)):
                nested_numbers.add(item_)       # 收集数字

    for item in lst:
        if isinstance(item, list):
            collect_numbers(item)  # 递归

    # 递归检查每一层的相邻数字对
    def check_adjacent(sub_lst):
        n = len(sub_lst)
        for i in range(n):
            if not isinstance(sub_lst[i], (int, float)):
                continue
            product = sub_lst[i]
            factors = [sub_lst[i]]  # 记录参与乘积的数字
            # 从 i 开始，不断累乘后面的相邻数字
            for j in range(i + 1, n):
                if not isinstance(sub_lst[j], (int, float)):
                    break  # 遇到列表就中断，因为不相邻了
                product *= sub_lst[j]
                factors.append(sub_lst[j])  # 加入当前数字
                expression = " * ".join(str(f) for f in factors)
                if product in nested_numbers:
                    return True, f'{lst} is grandma list because [{product}] contains the product {expression}'
        # 继续递归检查子列表
        for item in sub_lst:
            if isinstance(item, list):
                result_, reason_ = check_adjacent(item)
                if result_:
                    return result_, reason_
        return False, f'{lst} is not a grandma list'

    return check_adjacent(lst)


if __name__ == '__main__':
    print(find_longest_recurrent_substring(['milk', 'catalog', 'c+', 'python', 'cat', 'dog']))

    NUTRITIONAL_TEXT = 'Additifs nutritionnels : Vitamine C-D3 : 160 UI, Fer (3b103) : 4mg, Iode (3b202) : 0,28 mg, Cuivre (3b405, 3b406) : 2,2 mg,Manganèse (3b502, 3b503, 3b504) : 1,1 mg, Zinc (3b603,3b605, 3b606) : 11 mg –Clinoptilolited’origine sédimentaire : 2 g. Protéine : 11,0 % - Teneur en matières grasses : 4,5 % - Cendres brutes : 1,7 % - Cellulose brute : 0,5 % - Humidité : 80,0 %.'
    print(parse_nutritional_values(NUTRITIONAL_TEXT ))

    list_nums = [1, 2, [[4, 5], [4, 7]], 5, 4, [[95], [2]]]
    # list_nums = [5, 9, 4, [[8, 7]], 4, 7, [[5]]]
    result, reason = is_grandma_list(list_nums)
    print(reason)


