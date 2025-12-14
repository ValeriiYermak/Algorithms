def find_min_max(arr, left, right):

    # Базовий випадок: один елемент
    if left == right:
        return arr[left], arr[left]

    # Базовий випадок: два елементи
    if right == left + 1:
        if arr[left] < arr[right]:
            return arr[left], arr[right]
        else:
            return arr[right], arr[left]

    # Рекурсивний поділ
    mid = (left + right) // 2

    min_left, max_left = find_min_max(arr, left, mid)
    min_right, max_right = find_min_max(arr, mid + 1, right)

    # Об'єднання результатів
    return min(min_left, min_right), max(max_left, max_right)



numbers = [7, 2, 9, 4, 1, 17, 25, 96, 82, 17, 0.15, 8, 5]

result = find_min_max(numbers, 0, len(numbers) - 1)

print(result)
