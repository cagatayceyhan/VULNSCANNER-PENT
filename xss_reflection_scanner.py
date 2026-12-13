import argparse
import html
import json
import secrets
import urllib.parse
import urllib.request


def scan(url, parameter, timeout):
    marker = "XSSCHECK" + secrets.token_hex(5)
    probes = [marker, '<' + marker + '>', '"' + marker + '"', "'" + marker + "'"]
    results = []
    for probe in probes:
        parts = urllib.parse.urlsplit(url)
        query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        query = [(key, value) for key, value in query if key != parameter]
        query.append((parameter, probe))
        target = urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))
        request = urllib.request.Request(target, headers={"User-Agent": "XSSReflectionCheck/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read(1_000_000).decode(response.headers.get_content_charset() or "utf-8", errors="replace")
                status = response.status
        except Exception as error:
            results.append({"probe": probe, "error": str(error)})
            continue
        exact = probe in body
        encoded = html.escape(probe, quote=True) in body
        results.append({"probe": probe, "status": status, "raw_reflection": exact, "html_escaped_reflection": encoded})
    return results


def main():
    parser = argparse.ArgumentParser(description="HTTP yanıtında XSS açısından girdi yansımasını kontrol eder")
    parser.add_argument("url", help="Örnek: http://127.0.0.1:8000/search")
    parser.add_argument("--param", default="q", help="Sorgu parametresi")
    parser.add_argument("--timeout", type=float, default=5)
    args = parser.parse_args()
    parts = urllib.parse.urlsplit(args.url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        parser.error("Geçerli bir http veya https URL girin")
    results = scan(args.url, args.param, args.timeout)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print("Ham yansıma olası risk işaretidir. XSS doğrulaması için bağlam ve tarayıcı davranışı ayrıca incelenmelidir.")


if __name__ == "__main__":
    main()
