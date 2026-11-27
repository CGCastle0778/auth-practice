from password_utils import hash_password, verify_password

password = "correct-horse-battery-staple"

stored_hash = hash_password(password)
print("HASH:", stored_hash)

print("Correct candidate:", verify_password(stored_hash, "correct-horse-battery-staple"))
print("Incorrect candidate:", verify_password(stored_hash, "wrong-password"))