import pytest
import requests
import time

API_URL = "http://localhost:8080"

def test_create_and_cache_flow():
    # 1. Create a Product
    payload = {
        "name": "Test Laptop",
        "description": "High performance",
        "price": 999.99,
        "stock_quantity": 10
    }
    create_res = requests.post(f"{API_URL}/products", json=payload)
    assert create_res.status_code == 201
    product_id = create_res.json()["id"]

    # 2. First GET (Cache Miss - Database Fetch)
    start_miss = time.time()
    get_res_1 = requests.get(f"{API_URL}/products/{product_id}")
    duration_miss = time.time() - start_miss
    assert get_res_1.status_code == 200

    # 3. Second GET (Cache Hit - Super Fast)
    start_hit = time.time()
    get_res_2 = requests.get(f"{API_URL}/products/{product_id}")
    duration_hit = time.time() - start_hit
    assert get_res_2.status_code == 200
    
    # Logic: Hit should be faster than Miss (usually)
    print(f"\nMiss time: {duration_miss:.4f}s, Hit time: {duration_hit:.4f}s")

def test_cache_invalidation():
    # 1. Create product
    payload = {"name": "Old Name", "description": "...", "price": 10, "stock_quantity": 5}
    product_id = requests.post(f"{API_URL}/products", json=payload).json()["id"]

    # 2. Cache it
    requests.get(f"{API_URL}/products/{product_id}")

    # 3. Update it (This triggers Invalidation)
    requests.put(f"{API_URL}/products/{product_id}", json={"name": "New Name"})

    # 4. Get again - Should fetch from DB (Miss) and show NEW name
    final_res = requests.get(f"{API_URL}/products/{product_id}")
    assert final_res.json()["name"] == "New Name"