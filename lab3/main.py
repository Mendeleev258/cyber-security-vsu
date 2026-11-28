from math import isqrt
from string import ascii_uppercase

P = 7
Q = 13
PLAINTEXT = "ALPHA"
ALPHABET = ascii_uppercase


def is_prime(number: int) -> bool:
    return number >= 2 and all(
        number % divisor != 0 for divisor in range(2, isqrt(number) + 1)
    )


def extended_gcd(a: int, b: int) -> tuple[int, int]:
    """Вернуть НОД и коэффициент при исходном a в тождестве Безу."""
    coefficient, next_coefficient = 1, 0
    while b:
        quotient, remainder = divmod(a, b)
        a, b = b, remainder
        coefficient, next_coefficient = (
            next_coefficient,
            coefficient - quotient * next_coefficient,
        )
    return a, coefficient


def generate_keys(p: int, q: int) -> tuple[int, int, int, int]:
    if p == q or not is_prime(p) or not is_prime(q):
        raise ValueError("p и q должны быть различными простыми числами.")

    n = p * q
    phi = (p - 1) * (q - 1)
    for e in range(2, phi):
        gcd, coefficient = extended_gcd(e, phi)
        if gcd == 1:
            # e × coefficient ≡ 1 (mod φ), выбираем положительный остаток.
            return n, phi, e, coefficient % phi
    raise ValueError("Для заданных p и q нет подходящей экспоненты e.")


def encrypt(message: str, public_key: tuple[int, int]) -> list[int]:
    e, n = public_key
    if any(letter not in ALPHABET for letter in message):
        raise ValueError("Сообщение должно содержать только латинские буквы A–Z.")

    # Кодируем A → 1, B → 2, …, Z → 26 и шифруем каждую букву.
    blocks = [ALPHABET.index(letter) + 1 for letter in message]
    if any(block >= n for block in blocks):
        raise ValueError("Каждый блок открытого сообщения должен быть меньше n.")
    return [pow(block, e, n) for block in blocks]


def decrypt(ciphertext: list[int], private_key: tuple[int, int]) -> str:
    d, n = private_key
    if any(not 0 <= block < n for block in ciphertext):
        raise ValueError("Блок шифртекста должен находиться в диапазоне [0, n).")
    blocks = [pow(block, d, n) for block in ciphertext]
    if any(not 1 <= block <= len(ALPHABET) for block in blocks):
        raise ValueError("Расшифрованный блок не соответствует латинской букве.")
    return "".join(ALPHABET[block - 1] for block in blocks)


def main() -> None:
    n, phi, e, d = generate_keys(P, Q)
    public_key = (e, n)
    private_key = (d, n)
    ciphertext = encrypt(PLAINTEXT, public_key)
    decrypted = decrypt(ciphertext, private_key)

    print(f"p = {P}, q = {Q}")
    print(f"n = {n}, φ(n) = {phi}, e = {e}, d = {d}")
    print(f"Открытый ключ (e, n): {public_key}")
    print(f"Закрытый ключ (d, n): {private_key}")
    print(f"Открытое сообщение: {PLAINTEXT}")
    print("Зашифрованное сообщение:", *ciphertext)
    print(f"Расшифрованное сообщение: {decrypted}")


if __name__ == "__main__":
    main()
