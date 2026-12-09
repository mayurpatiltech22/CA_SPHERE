from shared.ai_service import (
    get_ai_client,
    generate_response,
    analyze_document,
    generate_structured_response,
    module_ai_assistant
)


print("\n========== CA_SPHERE LOCAL AI SERVICE TEST ==========\n")


try:

    # TEST 1: AI CLIENT

    print("1. Testing Ollama client...")

    client = get_ai_client()

    print("PASS: Ollama client initialized")


    # TEST 2: TEXT GENERATION

    print("\n2. Testing text generation...")

    result = generate_response(
        prompt="Explain bank reconciliation in two sentences."
    )

    print("PASS: Text generation working")
    print("Response:", result["response"])


    # TEST 3: DOCUMENT ANALYSIS

    print("\n3. Testing document analysis...")

    result = analyze_document(
        document_text="""
        Invoice Number: INV-101
        Vendor: ABC Traders
        Total Amount: 15000
        GST: 2700
        """,
        task="Summarize the invoice details."
    )

    print("PASS: Document analysis working")
    print("Response:", result["response"])


    # TEST 4: STRUCTURED JSON

    print("\n4. Testing structured JSON response...")

    result = generate_structured_response(
        prompt="""
        Return invoice information with:
        vendor, invoice_number, amount.

        Use:
        Vendor: ABC Traders
        Invoice Number: INV-101
        Amount: 15000
        """,
        instructions="Extract the supplied invoice information."
    )

    print("PASS: Structured JSON generation working")
    print("Response:", result["response"])


    # TEST 5: MODULE AI ASSISTANT

    print("\n5. Testing module AI assistant...")

    result = module_ai_assistant(
        module_name="GST Return",
        question="What is the purpose of GSTR-1?"
    )

    print("PASS: Module AI assistant working")
    print("Response:", result["response"])


    print("\n==============================================")
    print("ALL AI SERVICE TESTS COMPLETED SUCCESSFULLY")
    print("==============================================")

except Exception as e:

    print("\nAI SERVICE TEST FAILED!")
    print("Error:", str(e))