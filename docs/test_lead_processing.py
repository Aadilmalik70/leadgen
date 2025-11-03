"""Test script to diagnose lead processing issues"""
import asyncio
from app.dependencies import get_supabase_client, get_llm_client
from app.services.lead_service import LeadService

async def test_process_lead():
    """Test processing a single lead"""
    try:
        # Get clients
        db = get_supabase_client()
        llm = get_llm_client()

        # Create service
        service = LeadService(db, llm)

        # Process lead 2 without email generation
        print("Processing lead 2...")
        result = await service.process_lead(
            lead_id=2,
            client_id=1,
            generate_email=False
        )

        print("✅ SUCCESS!")
        print(f"Result: {result}")

    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_process_lead())
