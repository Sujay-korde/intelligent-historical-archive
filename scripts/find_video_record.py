import urllib.request
import json

url = 'https://relation-caution-andreas-stays.trycloudflare.com/api/v1/search?q=video&limit=15'
res = json.loads(urllib.request.urlopen(url).read())
print(f"Total results: {res['total_results']}")
for r in res['results']:
    doc = r['document']
    prev = r.get('available_preview_information') or {}
    print(f"ID: {doc['id']}")
    print(f"  Title: {doc['title']}")
    print(f"  Record Type: {doc['record_type']}")
    print(f"  Relevance Score: {r['relevance_score']}")
    print(f"  Media: has_media={prev.get('has_media')}, type={prev.get('media_type')}, preview_url={prev.get('preview_url')}")
    print()
