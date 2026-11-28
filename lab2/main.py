from argparse import ArgumentParser
from itertools import cycle
from string import ascii_uppercase

PLAINTEXT = "SHIFROVANIE"
KEY = "ALPHA"
ALPHABET = ascii_uppercase


def _transform(text: str, key: str, direction: int) -> str:
    if not key or any(letter not in ALPHABET for letter in key):
        raise ValueError("Ключ должен содержать только заглавные латинские буквы A–Z.")
    if any(letter not in ALPHABET for letter in text):
        raise ValueError("Текст должен содержать только заглавные латинские буквы A–Z.")

    size = len(ALPHABET)
    return "".join(
        ALPHABET[(ALPHABET.index(letter) + direction * ALPHABET.index(key_letter)) % size]
        for letter, key_letter in zip(text, cycle(key))
    )


def encrypt(plaintext: str, key: str) -> str:
    return _transform(plaintext, key, direction=1)


def decrypt(ciphertext: str, key: str) -> str:
    return _transform(ciphertext, key, direction=-1)


def main() -> None:
    parser = ArgumentParser(description="Шифрование и расшифровка методом Виженера.")
    parser.add_argument("--text", default=PLAINTEXT, help="открытый текст (A–Z)")
    parser.add_argument("--key", default=KEY, help="ключевое слово (A–Z)")
    args = parser.parse_args()

    try:
        ciphertext = encrypt(args.text, args.key)
        plaintext = decrypt(ciphertext, args.key)
    except ValueError as error:
        parser.error(str(error))

    print(f"Открытый текст:    {args.text}")
    print(f"Ключ:              {args.key}")
    print(f"Зашифрованный:     {ciphertext}")
    print(f"Расшифрованный:    {plaintext}")


if __name__ == "__main__":
    main()
