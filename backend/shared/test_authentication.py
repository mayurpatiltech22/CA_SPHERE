from shared.authentication import (
    get_auth_client,
    register_user,
    login_user,
    verify_access_token,
    get_authenticated_user
)


def test_authentication():

    print("\n========== CA_SPHERE AUTHENTICATION TEST ==========")

    try:

        # 1. Test Supabase Auth client

        print("\n1. Testing authentication client...")

        client = get_auth_client()

        assert client is not None

        print("PASS: Authentication client initialized")

        # 2. Test registration function availability

        print("\n2. Testing registration service...")

        assert callable(register_user)

        print("PASS: Registration service available")

        # 3. Test login function availability

        print("\n3. Testing login service...")

        assert callable(login_user)

        print("PASS: Login service available")

        # 4. Test token verification function

        print("\n4. Testing token verification service...")

        assert callable(verify_access_token)

        print("PASS: Token verification service available")

        # 5. Test authenticated user function

        print("\n5. Testing authenticated user service...")

        assert callable(get_authenticated_user)

        print("PASS: User information service available")

        print("\n==============================================")
        print("SUCCESS: AUTHENTICATION SERVICE INITIALIZED!")
        print("==============================================")

    except Exception as error:

        print("\nAUTHENTICATION TEST FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    test_authentication()