from shared.database import get_supabase_client


def test_connection():

    try:
        supabase = get_supabase_client()

        print("Supabase client initialized successfully!")

        # Test access to the profiles table
        response = (
            supabase
            .table("profiles")
            .select("id")
            .limit(1)
            .execute()
        )

        print("Database API is responding successfully!")
        print("Test query result:", response.data)

    except Exception as error:

        print("Supabase connection failed!")
        print("Error:", error)


if __name__ == "__main__":
    test_connection()