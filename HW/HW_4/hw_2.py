# =========================================================
# БАЗОВИЙ КЛАС TRIE
# =========================================================

class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.value = None


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def put(self, key: str, value):
        if not isinstance(key, str):
            raise TypeError("Key must be a string")

        node = self.root
        for char in key:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]

        node.is_end = True
        node.value = value


# =========================================================
# КЛАС HOMEWORK
# =========================================================

class Homework(Trie):

    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError("Pattern must be a string")

        if pattern == "":
            return 0

        count = 0

        def dfs(node, current_word):
            nonlocal count
            if node.is_end and current_word.endswith(pattern):
                count += 1
            for char, child in node.children.items():
                dfs(child, current_word + char)

        dfs(self.root, "")
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError("Prefix must be a string")

        if prefix == "":
            return False

        node = self.root
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]

        return True


# =========================================================
# ТЕСТИ (З УМОВИ ЗАВДАННЯ)
# =========================================================

if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]

    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів із суфіксом
    assert trie.count_words_with_suffix("e") == 1      # apple
    assert trie.count_words_with_suffix("ion") == 1    # application
    assert trie.count_words_with_suffix("a") == 1      # banana
    assert trie.count_words_with_suffix("at") == 1     # cat

    # Перевірка префіксів
    assert trie.has_prefix("app") is True              # apple, application
    assert trie.has_prefix("bat") is False
    assert trie.has_prefix("ban") is True              # banana
    assert trie.has_prefix("ca") is True               # cat

    print("All tests passed successfully ✅")
