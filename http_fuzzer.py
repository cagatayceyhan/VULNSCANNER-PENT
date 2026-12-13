import argparse
import json
import random
import urllib.error
import urllib.parse
import urllib.request

CASES = ["", "A" * 1024, "0", "-1", "null", "'\"<>\\", "😀" * 100]


def main():
    parser = argparse.ArgumentParser(description="HTTP giriş dayanıklılığı testi")
    parser.add_argument("url", help="Test edilecek URL, örn. http://127.0.0.1:8000/search")
    parser.add_argument("--param", default="q", help="Test edilecek sorgu parametresi")
    parser.add_argument("--count", type=int, default=20)
    args = parser.parse_args()
    if args.count < 1 or args.count > 100:
        parser.error("--count 1 ile 100 arasında olmalı")
    results = []
    for value in (CASES + [str(random.randint(-10**9, 10**9)) for _ in range(args.count)])[:args.count]:
        parts = urllib.parse.urlsplit(args.url)
        query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        query.append((args.param, value))
        url = urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                status = response.status
        except urllib.error.HTTPError as error:
            status = error.code
        except Exception as error:
            status = type(error).__name__
        results.append({"input": value[:80], "status": status})
        print(f"{status}: {value[:40]!r}")
    with open("fuzz-results.json", "w", encoding="utf-8") as output:
        json.dump(results, output, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
