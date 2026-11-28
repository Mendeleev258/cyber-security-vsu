PLAINTEXT = "ШИФРОВАНИЕ_ПЕРЕСТАНОВКОЙ_"
ROW_KEY = (3, 1, 2, 5, 4)
COLUMN_KEY = (4, 5, 2, 1, 3)


def _matrix_positions(row_key, column_key):
    for key in (row_key, column_key):
        if not key or sorted(key) != list(range(1, len(key) + 1)):
            raise ValueError("Ключ должен быть перестановкой чисел от 1 до его длины.")

    # Позиции символов открытого текста при чтении матрицы по столбцам.
    row_offsets = {
        row: index * len(column_key) for index, row in enumerate(row_key)
    }
    return [
        row_offsets[row] + column - 1
        for column in column_key
        for row in range(1, len(row_key) + 1)
    ]


def encrypt(plaintext, row_key, column_key):
    positions = _matrix_positions(row_key, column_key)
    if len(plaintext) != len(positions):
        raise ValueError("Длина открытого текста должна совпадать с размером матрицы.")
    return "".join(plaintext[position] for position in positions)


def decrypt(ciphertext, row_key, column_key):
    positions = _matrix_positions(row_key, column_key)
    if len(ciphertext) != len(positions):
        raise ValueError("Длина шифртекста должна совпадать с размером матрицы.")

    plaintext = [""] * len(positions)
    for position, symbol in zip(positions, ciphertext):
        plaintext[position] = symbol
    return "".join(plaintext)


def main():
    ciphertext = encrypt(PLAINTEXT, ROW_KEY, COLUMN_KEY)
    decrypted = decrypt(ciphertext, ROW_KEY, COLUMN_KEY)
    print(f"Открытый текст:    {PLAINTEXT}")
    print(f"Зашифрованный:     {ciphertext}")
    print(f"Расшифрованный:    {decrypted}")


if __name__ == "__main__":
    main()
