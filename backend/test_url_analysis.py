"""Quick end-to-end test of the new URL analysis endpoint."""
import urllib.request
import json

def test_url(url_to_test):
    body = json.dumps({"url": url_to_test}).encode()
    req = urllib.request.Request(
        "http://localhost:8000/api/analyze/url",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        data = json.loads(resp.read())
        print(f"\n✅ URL: {url_to_test}")
        print(f"   source        : {data['source']}")
        print(f"   domain        : {data['domain']}")
        print(f"   page_title    : {data['page_title']}")
        print(f"   risk_score    : {data['risk_score']} ({data['risk_score_value']}/100)")
        print(f"   total_patterns: {data['results'][0]['total_patterns']}")
        print(f"   text_preview  : {(data.get('extracted_text_preview') or '')[:80]}…")
        for p in data['results'][0]['patterns']:
            print(f"     - {p['dark_pattern']:20s}  conf={p['confidence']}  sev={p['severity']}")
    except Exception as e:
        print(f"\n❌ {url_to_test}: {e}")

# Test two different URLs — results must differ
test_url("https://example.com")
test_url("https://httpbin.org")

# Test invalid URL
body = json.dumps({"url": "not-a-url"}).encode()
req = urllib.request.Request(
    "http://localhost:8000/api/analyze/url",
    data=body,
    headers={"Content-Type": "application/json"},
    method="POST",
)
try:
    urllib.request.urlopen(req, timeout=10)
    print("\n❌ Should have rejected invalid URL")
except urllib.error.HTTPError as e:
    print(f"\n✅ Invalid URL correctly rejected: HTTP {e.code}")
