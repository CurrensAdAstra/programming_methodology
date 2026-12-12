from pricing import calculate_total


def main() -> None:
    price = int(input("단가(원): "))
    quantity = int(input("수량: "))
    print(f"합계: {calculate_total(price, quantity)}원")


if __name__ == "__main__":
    main()
