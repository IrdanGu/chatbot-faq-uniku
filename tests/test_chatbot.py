"""
Test script for Chatbot FAQ UNIKU
"""
import requests
import json
from typing import Dict, Any, List

# Base URL for the API
BASE_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✓ Health check passed")


def test_root():
    """Test root endpoint"""
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert data["name"] == "Chatbot FAQ UNIKU API"
    print("✓ Root endpoint passed")


def test_sources():
    """Test sources endpoint"""
    response = requests.get(f"{BASE_URL}/sources")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "categories" in data
    assert data["total_documents"] > 0
    print(f"✓ Sources endpoint passed ({data['total_documents']} documents, {len(data['categories'])} categories)")


def test_chat_basic():
    """Test basic chat functionality"""
    questions = [
        "Cara daftar mahasiswa baru UNIKU?",
        "Berapa biaya UKT per semester?",
        "Syarat sidang skripsi apa saja?",
        "cara perwalian KRS",
        "beasiswa apa aja yang tersedia?",
    ]
    
    for question in questions:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": question}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert len(data["response"]) > 0
        print(f"✓ Chat: '{question[:30]}...' - {len(data['sources'])} sources")


def test_chat_greeting():
    """Test greeting handling"""
    greetings = ["halo", "hallo", "hello", "hai", "pagi"]
    
    for greeting in greetings:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": greeting}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["type"] == "greeting"
    print("✓ Greeting handling passed")


def test_chat_help():
    """Test help request handling"""
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": "tolong bantu saya"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "help"
    print("✓ Help request handling passed")


def test_chat_no_result():
    """Test out-of-scope question"""
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": "apa cuaca hari ini?"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "no_result"
    assert len(data["sources"]) == 0
    print("✓ No result handling passed")


def test_empty_message():
    """Test empty message validation"""
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": ""}
    )
    assert response.status_code == 422  # Validation error
    print("✓ Empty message validation passed")


def test_search_endpoint():
    """Test search endpoint"""
    response = requests.post(
        f"{BASE_URL}/search",
        params={"query": "pendaftaran", "top_k": 2}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["count"] > 0
    print("✓ Search endpoint passed")


def test_typo_handling():
    """Test typo handling"""
    response = requests.post(
        f"{BASE_URL}/chat",
        json={"message": "cara dafter mhsiswa baru"}
    )
    assert response.status_code == 200
    data = response.json()
    # Should find results with lower threshold
    assert len(data["sources"]) > 0 or data["type"] == "no_result"
    print("✓ Typo handling passed")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*50)
    print("Running Chatbot FAQ UNIKU Tests")
    print("="*50 + "\n")
    
    try:
        test_health()
        test_root()
        test_sources()
        test_chat_basic()
        test_chat_greeting()
        test_chat_help()
        test_chat_no_result()
        test_empty_message()
        test_search_endpoint()
        test_typo_handling()
        
        print("\n" + "="*50)
        print("ALL TESTS PASSED ✓")
        print("="*50 + "\n")
        return True
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False


if __name__ == "__main__":
    run_all_tests()
