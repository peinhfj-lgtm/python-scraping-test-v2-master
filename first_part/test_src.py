# Your tests here
from first_part.src import find_longest_recurrent_substring, parse_nutritional_values, is_grandma_list


def test1_find_longest_recurrent_substring():
    assert find_longest_recurrent_substring(['milk', 'catalog', 'c+', 'python', 'cat', 'dog']) == 'cat'
    assert find_longest_recurrent_substring(['abc123']) == ''
    assert find_longest_recurrent_substring([]) == ''
    assert find_longest_recurrent_substring(['abc111', 'def222']) == ''
    assert find_longest_recurrent_substring(['abcd', 'abce', 'abcf']) == 'abc'

def test2_parse_nutritional_values():
    text = "Additifs nutritionnels : Vitamine C-D3 : 160 UI, Fer (3b103) : 4mg, Iode (3b202) : 0,28 mg, Cuivre (3b405, 3b406) : 2,2 mg,Manganèse (3b502, 3b503, 3b504) : 1,1 mg, Zinc (3b603,3b605, 3b606) : 11 mg –Clinoptilolited’origine sédimentaire : 2 g. Protéine : 11,0 % - Teneur en matières grasses : 4,5 % - Cendres brutes : 1,7 % - Cellulose brute : 0,5 % - Humidité : 80,0 %."
    result = parse_nutritional_values(text)

    assert result["Vitamine C-D3"] == "160 UI"
    assert result["Fer (3b103)"] == "4mg"
    assert result["Iode (3b202)"] == "0,28 mg"

    assert "Additifs nutritionnels" not in result

def test3_is_grandma_list():
    result, reason = is_grandma_list([1, 2, [[4, 5], [4, 7]], 5, 4, [[95], [2]]])
    assert result is True
    print(reason)

    result, reason = is_grandma_list([5, 9, 4, [[8, 7]], 4, 7, [[5]]])
    assert result is False
    print(reason)

    result, reason = is_grandma_list([1, 2, 3, 4, 5, 9, 4, [[8, 7]], 4, 7, [[120]]])
    assert result is True
    print(reason)
