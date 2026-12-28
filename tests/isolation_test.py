from getpass import getpass
from db import new_client, add_assignment_row, list_assignment_rows

client_a = new_client()
client_b = new_client()

email_a = input("Account A email: ")
password_a = getpass("Account A password: ")
email_b = input("Account B email: ")
password_b = getpass("Account B password: ")

client_a.auth.sign_in_with_password({"email": email_a, "password": password_a})
client_b.auth.sign_in_with_password({"email": email_b, "password": password_b})


add_assignment_row(client_a, "Isolation Test", "Secret Quiz", "2026-12-30")  # A saves a row
print("A sees:", list_assignment_rows(client_a, ""))  # expect: the Secret Quiz row

print("B sees before adding:", list_assignment_rows(client_b, ""))  # expect: [] because B has no rows, and A's row must be hidden

add_assignment_row(client_b, "Isolation Test", "Secret Quiz", "2026-12-30")  # B saves the same row; this works because B's rows are separate from A's
print("B sees after adding:", list_assignment_rows(client_b, ""))  # expect: exactly ONE row, B's own

