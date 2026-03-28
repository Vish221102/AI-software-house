import random
import string

def generate_password(length):
    # Define character sets
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    special_characters = "!@#$%^&*()_+" # Curated set as per plan

    # Combine all characters into a single pool
    all_characters = uppercase + lowercase + digits + special_characters

    password = []

    # Ensure at least one of each type (if length allows)
    # This guarantees a strong password with diverse characters
    if length >= 4:
        password.append(random.choice(uppercase))
        password.append(random.choice(lowercase))
        password.append(random.choice(digits))
        password.append(random.choice(special_characters))
        remaining_length = length - 4
    else:
        # If length is less than 4, we can't guarantee all types,
        # so we just fill with random characters from the combined pool.
        remaining_length = length

    # Fill the rest of the password with random characters from the combined pool
    for _ in range(remaining_length):
        password.append(random.choice(all_characters))

    # Shuffle the password list to randomize the order of the initial guaranteed characters
    random.shuffle(password)

    # Join the list of characters to form the final password string
    return "".join(password)

def main():
    """
    Main function to handle user input and password generation.
    """
    while True:
        try:
            length_str = input("Enter the desired password length: ")
            length = int(length_str)
            if length <= 0:
                print("Password length must be a positive number.")
            else:
                break # Exit loop if input is valid
        except ValueError:
            print("Invalid input. Please enter a number.")

    # Generate the password using the validated length
    password = generate_password(length)
    print(f"Generated Password: {password}")

if __name__ == "__main__":
    main()