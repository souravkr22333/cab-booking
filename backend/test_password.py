from app.auth import get_password_hash, verify_password

# Test with a long password
long_password = "a" * 100  # 100 bytes
print(f"Original password length: {len(long_password)} bytes")

hashed = get_password_hash(long_password)
print(f"Hashed password: {hashed}")

# Verify
is_valid = verify_password(long_password, hashed)
print(f"Verification successful: {is_valid}")

# Test with multi-byte characters
multi_byte_password = "é" * 50  # Each é is 2 bytes, so 100 bytes
print(f"Multi-byte password length: {len(multi_byte_password.encode('utf-8'))} bytes")

hashed_multi = get_password_hash(multi_byte_password)
print(f"Hashed multi-byte password: {hashed_multi}")

is_valid_multi = verify_password(multi_byte_password, hashed_multi)
print(f"Multi-byte verification successful: {is_valid_multi}")
