def check_even_or_odd(number: int) -> None:
    if number % 2 == 0:
        print(f"{number} is even")
    else:
        print(f"{number} is odd")

if __name__ == "__main__":
    user_input = input("Enter an integer: ")
    try:
        n = int(user_input)
        check_even_or_odd(n)
    except ValueError:
        print("Invalid value. Please enter an integer.")

check_even_or_odd(7)
check_even_or_odd(10)

#new code!!

check_even_or_odd(89)
