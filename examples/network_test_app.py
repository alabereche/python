#!/usr/bin/env python3
"""
Network Test App - Tests network behavior under different simulated conditions.
"""

import asyncio
import time
import aiohttp
import requests
from sandbox_sdk import SandboxProfile, log_to_sandbox


async def test_network_speed():
    """Test network speed with simulated conditions."""
    sandbox = SandboxProfile()
    network_info = sandbox.get_network_info()
    
    print(f"🌐 Testing network with profile: {network_info}")
    log_to_sandbox(f"Network test started: {network_info}", "INFO")
    
    # Test HTTP requests
    test_urls = [
        "https://httpbin.org/json",
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://api.github.com/zen"
    ]
    
    print("\n📡 HTTP Request Tests:")
    print("-" * 30)
    
    for url in test_urls:
        try:
            start_time = time.time()
            response = requests.get(url, timeout=10)
            end_time = time.time()
            
            duration = (end_time - start_time) * 1000  # Convert to milliseconds
            
            print(f"✅ {url}")
            print(f"   Status: {response.status_code}")
            print(f"   Duration: {duration:.2f}ms")
            print(f"   Size: {len(response.content)} bytes")
            
            log_to_sandbox(f"HTTP request to {url}: {duration:.2f}ms", "DEBUG")
            
        except Exception as e:
            print(f"❌ {url}: {e}")
            log_to_sandbox(f"HTTP request failed {url}: {e}", "ERROR")
        
        # Simulate network delay based on profile
        if network_info.get('latency_ms'):
            await asyncio.sleep(int(network_info['latency_ms']) / 1000)


async def test_concurrent_requests():
    """Test concurrent network requests."""
    print("\n🔄 Concurrent Request Test:")
    print("-" * 30)
    
    async def fetch_url(session, url):
        try:
            start_time = time.time()
            async with session.get(url) as response:
                await response.text()
                duration = (time.time() - start_time) * 1000
                return f"✅ {url}: {duration:.2f}ms"
        except Exception as e:
            return f"❌ {url}: {e}"
    
    urls = [
        "https://httpbin.org/delay/1",
        "https://httpbin.org/delay/2", 
        "https://httpbin.org/json",
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://jsonplaceholder.typicode.com/posts/2"
    ]
    
    async with aiohttp.ClientSession() as session:
        start_time = time.time()
        results = await asyncio.gather(*[fetch_url(session, url) for url in urls])
        total_time = (time.time() - start_time) * 1000
        
        for result in results:
            print(f"  {result}")
        
        print(f"\n⏱️  Total concurrent time: {total_time:.2f}ms")
        log_to_sandbox(f"Concurrent requests completed in {total_time:.2f}ms", "INFO")


def test_bandwidth_simulation():
    """Test bandwidth limitations."""
    sandbox = SandboxProfile()
    network_info = sandbox.get_network_info()
    
    print("\n📊 Bandwidth Simulation Test:")
    print("-" * 30)
    
    bandwidth_limit = network_info.get('bandwidth_limit')
    if bandwidth_limit:
        print(f"🚦 Simulated bandwidth limit: {bandwidth_limit}")
        log_to_sandbox(f"Testing with bandwidth limit: {bandwidth_limit}", "INFO")
        
        # Download a test file to measure speed
        try:
            test_url = "https://httpbin.org/bytes/1024"  # 1KB test
            start_time = time.time()
            response = requests.get(test_url)
            end_time = time.time()
            
            duration = end_time - start_time
            size_kb = len(response.content) / 1024
            speed_kbps = size_kb / duration
            
            print(f"📥 Downloaded {size_kb:.2f} KB in {duration:.2f}s")
            print(f"📈 Measured speed: {speed_kbps:.2f} KB/s")
            
            log_to_sandbox(f"Bandwidth test: {speed_kbps:.2f} KB/s", "INFO")
            
        except Exception as e:
            print(f"❌ Bandwidth test failed: {e}")
            log_to_sandbox(f"Bandwidth test failed: {e}", "ERROR")
    else:
        print("🚀 No bandwidth limit configured")


async def main():
    """Main application logic."""
    print("🌐 Network Test Application")
    log_to_sandbox("Network Test App started", "INFO")
    
    try:
        # Test basic network functionality
        await test_network_speed()
        
        # Test concurrent requests
        await test_concurrent_requests()
        
        # Test bandwidth simulation
        test_bandwidth_simulation()
        
        print("\n✅ All network tests completed!")
        log_to_sandbox("All network tests completed successfully", "INFO")
        
    except Exception as e:
        print(f"❌ Network test failed: {e}")
        log_to_sandbox(f"Network test failed: {e}", "ERROR")
        raise


if __name__ == "__main__":
    asyncio.run(main())