from argparse import ArgumentParser
from enum import IntFlag
from random import Random


class Right(IntFlag):
    READ = 1
    WRITE = 2
    GRANT = 4


ADMIN = "Admin"
USERS = (ADMIN, "Ivan", "Sergey", "Boris", "Guest")
OBJECTS = ("Файл_1", "Файл_2", "CD-RW", "Дисковод")
COMMAND_RIGHTS = {"read": Right.READ, "write": Right.WRITE, "grant": Right.GRANT}
RIGHT_NAMES = {Right.READ: "Чтение", Right.WRITE: "Запись", Right.GRANT: "Передача прав"}
ALL_RIGHTS = Right.READ | Right.WRITE | Right.GRANT
OBJECT_NUMBERS = {str(number): obj for number, obj in enumerate(OBJECTS, start=1)}


class AccessMatrix:
    def __init__(self, rng: Random):
        # Три бита дают восемь сочетаний, включая запрет и полные права.
        self.rows = {
            user: {
                obj: ALL_RIGHTS if user == ADMIN else Right(rng.randint(0, int(ALL_RIGHTS)))
                for obj in OBJECTS
            }
            for user in USERS
        }

    def allows(self, user: str, obj: str, right: Right) -> bool:
        return (self.rows[user][obj] & right) == right

    def grant(self, sender: str, recipient: str, obj: str, right: Right) -> bool:
        if not self.allows(sender, obj, Right.GRANT | right):
            return False
        self.rows[recipient][obj] |= right
        return True


def show_rights(matrix: AccessMatrix, user: str) -> None:
    print(f"Права пользователя {user}:")
    for number, (obj, rights) in enumerate(matrix.rows[user].items(), start=1):
        if rights == ALL_RIGHTS:
            description = "Полные права"
        else:
            description = ", ".join(name for right, name in RIGHT_NAMES.items() if right & rights)
        print(f"  {number}. {obj}: {description or 'Запрет'}")


def show_matrix(matrix: AccessMatrix) -> None:
    def print_row(cells):
        print(" | ".join(f"{cell:<12}" for cell in cells).rstrip())

    print_row(("Пользователь", *OBJECTS))
    for user, objects in matrix.rows.items():
        masks = [
            "".join(right.name[0] for right in RIGHT_NAMES if right & rights)
            or "—"
            for rights in objects.values()
        ]
        print_row((user, *masks))
    print("R — чтение, W — запись, G — передача прав, — — запрет.")


def show_result(allowed: bool) -> None:
    if allowed:
        print("Операция прошла успешно.")
    else:
        print("Отказ в выполнении операции. Недостаточно прав.")


def choose_object() -> str | None:
    number = input(f"Номер объекта (1–{len(OBJECTS)}): ").strip()
    obj = OBJECT_NUMBERS.get(number)
    if obj is None:
        print("Неизвестный объект.")
    return obj


def grant_right(matrix: AccessMatrix, user: str, obj: str) -> None:
    if not matrix.allows(user, obj, Right.GRANT):
        show_result(False)
        return
    command = input("Какое право передаётся (read/write/grant)? ").strip().lower()
    right = COMMAND_RIGHTS.get(command)
    if right is None:
        print("Неизвестное право.")
        return
    recipient = input("Кому передаётся право? ").strip()
    if recipient not in matrix.rows:
        print("Неизвестный получатель.")
        return
    show_result(matrix.grant(user, recipient, obj, right))


def run_session(matrix: AccessMatrix, user: str) -> None:
    show_rights(matrix, user)
    print("Команды: read, write, grant, rights, matrix, quit.")
    while True:
        command = input("Жду ваших указаний > ").strip().lower()
        if command == "quit":
            print(f"Работа пользователя {user} завершена.")
            return
        if command == "rights":
            show_rights(matrix, user)
        elif command == "matrix":
            show_matrix(matrix)
        elif command in COMMAND_RIGHTS:
            obj = choose_object()
            if obj is None:
                continue
            if command == "grant":
                grant_right(matrix, user, obj)
            else:
                show_result(matrix.allows(user, obj, COMMAND_RIGHTS[command]))
        else:
            print("Неизвестная команда.")


def main() -> None:
    parser = ArgumentParser(description="Дискреционная модель доступа, вариант № 3.")
    parser.add_argument("--seed", type=int, help="повторить распределение прав для демонстрации")
    matrix = AccessMatrix(Random(parser.parse_args().seed))

    print("Пользователи:", ", ".join(USERS))
    print("Для завершения программы введите exit на экране входа.")
    try:
        while True:
            user = input("User: ").strip()
            if user == "exit":
                break
            if user not in matrix.rows:
                print("Идентификация не пройдена. Неизвестный пользователь.")
                continue
            print("Идентификация прошла успешно.")
            run_session(matrix, user)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
