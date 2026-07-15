"""
generate_dataset.py
--------------------
Generates a synthetic labeled dataset of web requests / URLs / inputs for
6 classes: Normal, SQLi, XSS, Phishing, CSRF, DDoS

This is a BASIC IMPLEMENTATION dataset (rule/template based, not scraped from
a real traffic dump) meant to demonstrate the LSTM+GRU pipeline end-to-end.
For a production/research version, replace this with a real dataset such as
CSIC 2010, ISCX, or a Kaggle malicious-URL dataset.
"""

import random
import csv

random.seed(42)

CLASSES = ["Normal", "SQLi", "XSS", "Phishing", "CSRF", "DDoS"]

domains = ["example.com", "shop.com", "mybank.com", "portal.org", "college.edu",
           "news.net", "service.io", "app.dev", "store.in", "cloudapp.co"]

paths = ["/home", "/login", "/products", "/search", "/profile", "/checkout",
         "/dashboard", "/api/users", "/blog/post", "/contact", "/settings"]

normal_params = ["id=12", "page=2", "q=laptop", "user=john", "sort=price",
                  "category=books", "lang=en", "ref=home", "session=abc123",
                  "token=xyz789"]

sqli_payloads = [
    "' OR '1'='1", "' OR 1=1--", "admin'--", "1; DROP TABLE users",
    "' UNION SELECT username, password FROM users--",
    "1' AND SLEEP(5)--", "' OR 'a'='a", "1 OR 1=1",
    "'; EXEC xp_cmdshell('dir')--", "' UNION SELECT NULL,NULL,NULL--"
]

xss_payloads = [
    "<script>alert('xss')</script>", "<img src=x onerror=alert(1)>",
    "<svg onload=alert(1)>", "javascript:alert(document.cookie)",
    "<iframe src=javascript:alert(1)>", "<body onload=alert('xss')>",
    "\"><script>alert(1)</script>", "<a href=javascript:alert(1)>click</a>",
    "<input onfocus=alert(1) autofocus>", "<script>document.location='http://evil.com'</script>"
]

phishing_domains = ["paypa1-secure.com", "bank0famerica-verify.com", "amaz0n-login.net",
                     "secure-update-account.info", "verify-your-account.top",
                     "login-appleid-support.com", "free-gift-claim.xyz",
                     "google-security-alert.com", "microsoft-billing-support.net",
                     "netflix-payment-update.com"]

csrf_snippets = [
    "<form action='http://target.com/transfer' method='POST'><input type='hidden' name='amount' value='10000'></form>",
    "<img src='http://target.com/delete_account?confirm=true'>",
    "<form action='/change_email' method='POST'><input name='email' value='attacker@evil.com'></form>",
    "fetch('http://target.com/api/transfer', {method:'POST', credentials:'include', body:'to=attacker&amt=5000'})",
    "<form action='http://bank.com/withdraw' method='POST'><input type='hidden' name='to' value='attacker_acc'></form>"
]

ddos_patterns = [
    "GET / HTTP/1.1 (rate: 5000 req/s from single IP)",
    "SYN flood detected: 12000 packets/sec to port 80",
    "repeated POST /login from 200 different IPs within 1s",
    "UDP flood: 8000 packets/sec targeting port 53",
    "HTTP flood: 10000 concurrent connections to /index.html",
    "ICMP flood detected from botnet cluster (50k pps)",
    "Slowloris attack: 3000 half-open connections held on port 80",
    "amplification attack via NTP monlist, 45x traffic multiplier"
]


def make_normal(n):
    rows = []
    for _ in range(n):
        d = random.choice(domains)
        p = random.choice(paths)
        params = random.sample(normal_params, k=random.randint(1, 3))
        url = f"http://{d}{p}?{'&'.join(params)}"
        rows.append((url, "Normal"))
    return rows


def make_sqli(n):
    rows = []
    for _ in range(n):
        d = random.choice(domains)
        p = random.choice(paths)
        payload = random.choice(sqli_payloads)
        param = random.choice(["id", "user", "search", "q", "username"])
        url = f"http://{d}{p}?{param}={payload}"
        rows.append((url, "SQLi"))
    return rows


def make_xss(n):
    rows = []
    for _ in range(n):
        d = random.choice(domains)
        p = random.choice(paths)
        payload = random.choice(xss_payloads)
        param = random.choice(["comment", "name", "q", "msg", "input"])
        url = f"http://{d}{p}?{param}={payload}"
        rows.append((url, "XSS"))
    return rows


def make_phishing(n):
    rows = []
    for _ in range(n):
        d = random.choice(phishing_domains)
        p = random.choice(["/login", "/verify", "/update", "/secure", "/account"])
        url = f"http://{d}{p}?redirect=true&session=" + str(random.randint(1000, 9999))
        rows.append((url, "Phishing"))
    return rows


def make_csrf(n):
    rows = []
    for _ in range(n):
        snippet = random.choice(csrf_snippets)
        rows.append((snippet, "CSRF"))
    return rows


def make_ddos(n):
    rows = []
    for _ in range(n):
        pattern = random.choice(ddos_patterns)
        rows.append((pattern, "DDoS"))
    return rows


def build_dataset(per_class=400, out_path="dataset.csv"):
    rows = []
    rows += make_normal(per_class)
    rows += make_sqli(per_class)
    rows += make_xss(per_class)
    rows += make_phishing(per_class)
    rows += make_csrf(per_class)
    rows += make_ddos(per_class)
    random.shuffle(rows)

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["request", "label"])
        writer.writerows(rows)

    print(f"Dataset written to {out_path} with {len(rows)} rows "
          f"({per_class} per class x {len(CLASSES)} classes)")


if __name__ == "__main__":
    build_dataset()
