def process_file(filename):
    result = []
    
    with open(filename, 'rb') as f:
        while True:
            data = f.read(4)
            if len(data) < 4:
                break
            num = int.from_bytes(data, 'little', signed=True)

            if num % 7 == 0:
                denominator = 73**2 + 29
                result_value = num * 100 / denominator
                result.append((num, result_value))
    print(f"Найдено чисел, кратных 7: {len(result)}")
    for num, val in result:
        print(f"{num} → {num} * 100 / 5358 = {val:.4f}")
    
    return result
process_file('data.bin')