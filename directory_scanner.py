import argparse
import concurrent.futures
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_PATHS = ["admin", "login", "robots.txt", "sitemap.xml", "api", "docs", "assets", "static"]


def check(base, path, timeout):
    path = path.strip().lstrip("/")
    if not path or path.startswith("#"):
        return None
    url = urllib.parse.urljoin(base.rstrip("/") + "/", urllib.parse.quote(path, safe="/.-_"))
    request = urllib.request.Request(url, headers={"User-Agent": "SimpleDirectoryScanner/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, url
    except urllib.error.HTTPError as error:
        return error.code, url
    except (urllib.error.URLError, TimeoutError) as error:
        return "ERROR", f"{url} ({error})"


def main():
    parser = argparse.ArgumentParser(description="Basit HTTP dizin tarayıcı")
    parser.add_argument("url", help="Temel URL")
    parser.add_argument("--wordlist", help="Her satırda bir yol içeren dosya")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args()
    parsed = urllib.parse.urlsplit(args.url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        parser.error("http:// veya https:// ile başlayan geçerli bir URL girin")
    if not 1 <= args.workers <= 10 or args.timeout <= 0:
        parser.error("workers 1-10 arasında, timeout sıfırdan büyük olmalı")
    if args.wordlist:
        with open(args.wordlist, encoding="utf-8") as file:
            paths = list(dict.fromkeys(line.strip() for line in file))
    else:
        paths = DEFAULT_PATHS
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(lambda path: check(args.url, path, args.timeout), paths):
            if result:
                status, url = result
                print(f"{status:>5}  {url}")


if __name__ == "__main__":
    main()
