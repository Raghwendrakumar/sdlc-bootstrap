def generate_fibonacci(count: int) -> list[int]:
    if count < 0:
        raise ValueError("Count must be a non-negative integer.")

    series: list[int] = []
    first, second = 0, 1

    for _ in range(count):
        series.append(first)
        first, second = second, first + second

    return series


def main() -> None:
    raw_value = input("Enter the number of terms: ").strip()

    try:
        count = int(raw_value)
        series = generate_fibonacci(count)
    except ValueError as error:
        print(f"Invalid input: {error}")
        return

    print("Fibonacci series:")
    print(" ".join(str(number) for number in series) or "No terms to display.")


if __name__ == "__main__":
    main()