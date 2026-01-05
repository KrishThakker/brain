"""
Test script for the Multi-Agent Brain System
Run this after starting the server to verify functionality
"""
import asyncio
import httpx
import json


BASE_URL = "http://localhost:8000"


async def test_health_check():
    """Test the health check endpoint"""
    print("\n🔍 Testing health check...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200


async def test_list_agents():
    """Test listing all agents"""
    print("\n🤖 Testing agent listing...")
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/agents")
        print(f"Status: {response.status_code}")
        print(f"Available Agents:")
        for agent, info in response.json().items():
            print(f"  - {agent}: {info['function']}")
        return response.status_code == 200


async def test_simple_query():
    """Test a simple query"""
    print("\n💬 Testing simple query...")
    
    query_data = {
        "query": "What is 2 + 2?",
        "session_id": None,
        "sensory_data": None,
        "context": None
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{BASE_URL}/query",
            json=query_data
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📝 Final Response: {result['response']}")
            print(f"\n🔄 Agents Called: {', '.join(result['agents_called'])}")
            print(f"\n📊 Session ID: {result['session_id']}")
            
            print("\n🔍 Execution Trace:")
            for log in result['execution_trace']:
                print(f"  - {log['agent_name']} ({log['execution_time_ms']:.2f}ms)")
                print(f"    Output: {log['output'][:100]}...")
                print(f"    Further help needed: {log['further_help_required']}")
                if log['suggested_next_agents']:
                    print(f"    Suggested next: {', '.join(log['suggested_next_agents'])}")
            
            return result['session_id']
        else:
            print(f"Error: {response.text}")
            return None


async def test_complex_query():
    """Test a more complex query"""
    print("\n🧠 Testing complex query...")
    
    query_data = {
        "query": "Explain how neural networks learn, and compare it to how the human brain learns",
        "session_id": None,
        "sensory_data": None,
        "context": None
    }
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{BASE_URL}/query",
            json=query_data
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📝 Final Response: {result['response'][:500]}...")
            print(f"\n🔄 Agents Called ({len(result['agents_called'])}): {', '.join(result['agents_called'])}")
            
            print("\n💡 Cached Insights:")
            for key, value in result['cached_insights'].items():
                print(f"  - {key}: {str(value)[:100]}...")
            
            return result['session_id']
        else:
            print(f"Error: {response.text}")
            return None


async def test_session_retrieval(session_id: str):
    """Test retrieving a session"""
    if not session_id:
        print("\n⚠️  Skipping session retrieval (no session ID)")
        return
    
    print(f"\n📂 Testing session retrieval for {session_id}...")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/session/{session_id}")
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Session found!")
            print(f"  - History entries: {len(result['history'])}")
            print(f"  - Active goals: {len(result['active_goals'])}")
            print(f"  - Agents called: {len(result['agents_called'])}")
            return True
        else:
            print(f"Error: {response.text}")
            return False


async def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Multi-Agent Brain System Test Suite")
    print("=" * 60)
    
    # Test 1: Health check
    health_ok = await test_health_check()
    if not health_ok:
        print("\n❌ Health check failed! Is the server running?")
        return
    
    # Test 2: List agents
    agents_ok = await test_list_agents()
    if not agents_ok:
        print("\n❌ Agent listing failed!")
        return
    
    # Test 3: Simple query
    session_id = await test_simple_query()
    
    # Test 4: Session retrieval
    if session_id:
        await test_session_retrieval(session_id)
    
    # Test 5: Complex query
    complex_session_id = await test_complex_query()
    
    print("\n" + "=" * 60)
    print("✅ Test suite completed!")
    print("=" * 60)


if __name__ == "__main__":
    print("\n⚠️  Make sure the server is running: uvicorn app.main:app --reload\n")
    asyncio.run(main())
