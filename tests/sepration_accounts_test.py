from getpass import getpass
from db import new_client, add_assignment_row, list_assignment_rows

client_a = new_client()
client_b = new_client()en

email_a = input("Account A email: ")
password_a = getpass("Account A password: ")
email_b = input("Account B email: ")
password_b = getpass("Account B password: ")

client_a.auth.sign_in_with_password({"email": email_a, "password": password_a})
client_b.auth.sign_in_with_password({"email": email_b, "password": password_b})

add_assignment_row(client_a, "Isolation Test", "Secret Quiz", "2026-12-30")
print("A sees:", list_assignment_rows(client_a, ""))
add_assignment_row(client_b, "Isolation Test", "Secret Quiz", "2026-12-30")
print("B sees:", list_assignment_rows(client_b, ""))