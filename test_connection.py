
print("Starting connection test...")

from groww_connection import groww

print("Groww object imported successfully!")

try:
    response = groww.get_user_profile()

    print("Successfully authenticated with Groww!")
    print(response)

except Exception as e:
    print("API Error:", type(e).__name__, str(e))
