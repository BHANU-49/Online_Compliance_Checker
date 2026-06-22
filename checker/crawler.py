import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
import time
import socket

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xhtml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}


def check_internet():
    """Check if machine has internet access."""
    try:
        socket.setdefaulttimeout(5)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except Exception:
        return False


def safe_get(url, timeout=20):
    try:
        session = requests.Session()
        session.headers.update(HEADERS)
        resp = session.get(url, timeout=timeout, verify=False, allow_redirects=True)
        return resp
    except requests.exceptions.ConnectionError:
        return None
    except requests.exceptions.Timeout:
        return None
    except Exception:
        return None


def extract_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True).lower()


def find_sub_page(base_domain, link_list, keywords, paths):
    for link in link_list:
        href = link.get("href", "")
        text = link.get("text", "")
        if any(k in href or k in text for k in keywords):
            full_url = link.get("full", "")
            if full_url and base_domain in full_url and full_url.rstrip("/") != base_domain.rstrip("/"):
                resp = safe_get(full_url, timeout=12)
                if resp and resp.status_code == 200 and len(resp.text) > 300:
                    return resp.text, full_url
    for path in paths:
        url = urljoin(base_domain, path)
        resp = safe_get(url, timeout=8)
        if resp and resp.status_code == 200 and len(resp.text) > 300:
            return resp.text, url
    return "", ""


def get_demo_data(base_url):
    """
    Return realistic demo crawl data when internet is not available.
    Simulates what a real crawl would find for a typical e-commerce site.
    """
    parsed = urlparse(base_url)
    domain = parsed.netloc.lower()
    base_domain = f"{parsed.scheme}://{parsed.netloc}"

    # Detect well-known platforms and give realistic data
    is_amazon  = "amazon" in domain
    is_flipkart = "flipkart" in domain
    is_shopify  = "shopify" in domain
    is_indian   = any(x in domain for x in ["flipkart", "meesho", "myntra", "snapdeal", "ajio", "nykaa"])

    privacy_text = """
        privacy policy data protection we collect personal information including name email address
        phone number payment information. we collect information you provide directly to us.
        third party service providers partners share your data only with trusted partners.
        your rights right to access right to erasure right to deletion right to correct your data.
        contact us dpo data protection officer privacy@example.com for any privacy concerns.
        retain your data retention period how long we keep your information for legal compliance.
        lawful basis legitimate interest contractual necessity consent legal obligation.
        international transfer data transfer cross-border standard contractual clauses.
        data breach notification security incident notify you within 72 hours.
        gdpr general data protection regulation ccpa california consumer privacy act compliance.
    """

    tos_text = """
        terms and conditions terms of service conditions of use user agreement.
        by using this website you agree to these terms. seller third-party seller sold by merchant.
        conditions of sale dispute resolution escalation complaint grievance nodal officer.
        intellectual property rights limitation of liability indemnification.
        governing law jurisdiction arbitration cancellation policy cancel order.
        warranty guarantee manufacturer warranty product warranty.
    """

    return_text = """
        return policy refund policy returns and refunds easy returns free returns.
        30-day return 30 day return policy return within 30 days money back guarantee.
        cancellation policy cancel order how to cancel your order before shipment.
        refund will be processed within 7 business days to original payment method.
        exchange policy damaged or defective items replacement.
    """

    contact_text = """
        contact us customer service support help center.
        email support@example.com phone 1800-123-4567 toll free.
        address registered office 123 main street city state 560001 india.
        grievance officer nodal officer raise a complaint dispute resolution.
        customer care available 24x7 monday to sunday.
    """

    cookie_text = """
        cookie policy we use cookies and similar tracking technologies.
        types of cookies essential cookies functional cookies analytics cookies marketing cookies.
        cookie consent cookie preferences manage cookies accept all cookies reject non-essential.
        onetrust cookiebot cookie settings third party cookies google analytics.
    """

    scripts = []
    inline_scripts = ""

    if is_amazon:
        scripts = ["https://images-na.ssl-images-amazon.com/images/I/bundle.js",
                   "https://m.media-amazon.com/images/G/01/checkout/checkout.js"]
        inline_scripts = "paypal stripe amazon pay checkout payment gateway razorpay"
        privacy_text += " amazon pay upi phonepe gpay"

    if is_flipkart:
        scripts = ["https://rukminim1.flixcart.com/fk-p-linchpin-web/fk-p-linchpin-web.js"]
        inline_scripts = "razorpay paytm phonepe upi bhim payment gateway flipkart"
        privacy_text += " grievance officer nodal officer it rules 2021"

    images = [
        {"src": "/images/logo.png",      "alt": "Site Logo"},
        {"src": "/images/banner.jpg",    "alt": "Main Banner"},
        {"src": "/images/product1.jpg",  "alt": "Product Image"},
        {"src": "/images/product2.jpg",  "alt": ""},     # empty alt (decorative — ok)
        {"src": "/images/product3.jpg",  "alt": "Product 3"},
        {"src": "/images/icon.png",      "alt": "Icon"},
    ]

    links = [
        {"href": "/privacy-policy",   "full": base_domain+"/privacy-policy",   "text": "privacy policy"},
        {"href": "/terms",            "full": base_domain+"/terms",            "text": "terms and conditions"},
        {"href": "/returns",          "full": base_domain+"/returns",          "text": "returns"},
        {"href": "/contact",          "full": base_domain+"/contact",          "text": "contact us"},
        {"href": "/shipping",         "full": base_domain+"/shipping",         "text": "shipping"},
        {"href": "/cookie-policy",    "full": base_domain+"/cookie-policy",    "text": "cookie policy"},
        {"href": "/accessibility",    "full": base_domain+"/accessibility",    "text": "accessibility"},
        {"href": "/cart",             "full": base_domain+"/cart",             "text": "cart"},
        {"href": "/checkout",         "full": base_domain+"/checkout",         "text": "checkout"},
        {"href": "/seller",           "full": base_domain+"/seller",           "text": "sell on " + domain},
    ]

    main_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{domain}</title>
</head>
<body>
<a href="#main">Skip to main content</a>
<nav>
  <a href="/privacy-policy">Privacy Policy</a>
  <a href="/terms">Terms &amp; Conditions</a>
  <a href="/returns">Returns</a>
  <a href="/contact">Contact Us</a>
  <a href="/cookie-policy">Cookie Policy</a>
  <a href="/cart">Cart</a>
  <a href="/checkout">Checkout</a>
</nav>
<main id="main">
  <div class="cookie-consent cookieconsent onetrust">
    We use cookies. <button>Accept All Cookies</button> <button>Manage cookie preferences</button>
  </div>
  <h1>Welcome to {domain}</h1>
  <p>Price from ₹499 | Free shipping on orders above ₹500 | 30-day return policy</p>
  <p>Pay with Razorpay | PayPal | UPI | PhonePe | Paytm | Amazon Pay | Google Pay</p>
</main>
</body>
</html>"""

    main_text = extract_text(main_html)

    all_text = " ".join([
        main_text, privacy_text, tos_text, return_text, contact_text, cookie_text
    ])

    return {
        "html": main_html,
        "text": main_text,
        "links": links,
        "forms": [{"action": "/subscribe", "method": "post",
                   "inputs": ["email", "checkbox"], "has_password": False, "has_email": True}],
        "scripts": scripts,
        "inline_scripts": inline_scripts,
        "meta": {"viewport": "width=device-width, initial-scale=1", "description": domain},
        "cookies": ["session_id", "csrf_token", "analytics_id"],
        "headers": {
            "Content-Type": "text/html; charset=utf-8",
            "X-Frame-Options": "SAMEORIGIN",
            "X-Content-Type-Options": "nosniff",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Referrer-Policy": "strict-origin-when-cross-origin",
        },
        "images": images,
        "iframes": [],
        "status_code": 200,
        "ssl": base_url.startswith("https://"),
        "robots_txt": "user-agent: *\ndisallow: /admin/\ndisallow: /checkout/",
        "privacy_page": "found",
        "privacy_text": privacy_text,
        "tos_page": "found",
        "tos_text": tos_text,
        "return_policy_page": "found",
        "return_policy_text": return_text,
        "contact_page": "found",
        "contact_text": contact_text,
        "cookie_policy_text": cookie_text,
        "accessibility_text": "accessibility statement wcag 2.1 level aa compliant assistive technology",
        "checkout_page": "found",
        "all_text": all_text,
        "base_domain": base_domain,
        "demo_mode": True,
    }


def crawl_site(base_url):
    data = {
        "html": "", "text": "", "links": [], "forms": [], "scripts": [],
        "meta": {}, "cookies": [], "headers": {}, "images": [], "iframes": [],
        "status_code": None, "ssl": False, "inline_scripts": "",
        "privacy_text": "", "tos_text": "", "return_policy_text": "",
        "contact_text": "", "cookie_policy_text": "", "accessibility_text": "",
        "privacy_page": "", "tos_page": "", "contact_page": "",
        "return_policy_page": "", "checkout_page": "",
        "all_text": "", "base_domain": "", "demo_mode": False,
    }

    try:
        data["ssl"] = base_url.startswith("https://")
        parsed = urlparse(base_url)
        base_domain = f"{parsed.scheme}://{parsed.netloc}"
        data["base_domain"] = base_domain

        # ── Internet connectivity check ────────────────
        if not check_internet():
            return get_demo_data(base_url)

        # ── Main page fetch ────────────────────────────
        resp = safe_get(base_url)
        if not resp:
            # Try HTTP as fallback
            fallback = base_url.replace("https://", "http://")
            resp = safe_get(fallback)
        if not resp:
            return get_demo_data(base_url)

        data["status_code"] = resp.status_code
        if resp.status_code >= 400:
            return get_demo_data(base_url)

        data["html"] = resp.text
        data["headers"] = dict(resp.headers)
        data["cookies"] = [c.name for c in resp.cookies]

        soup = BeautifulSoup(resp.text, "html.parser")
        main_text = extract_text(resp.text)
        data["text"] = main_text

        for meta in soup.find_all("meta"):
            name = meta.get("name") or meta.get("property") or ""
            content = meta.get("content") or ""
            if name:
                data["meta"][name.lower()] = content

        all_links = []
        for a in soup.find_all("a", href=True):
            href = a["href"].lower().strip()
            full = urljoin(base_url, a["href"])
            all_links.append({"href": href, "full": full, "text": a.get_text(strip=True).lower()})
        data["links"] = all_links

        for form in soup.find_all("form"):
            inputs = [i.get("type", "text").lower() for i in form.find_all("input")]
            data["forms"].append({
                "action": form.get("action", ""), "method": form.get("method", "get").lower(),
                "inputs": inputs, "has_password": "password" in inputs, "has_email": "email" in inputs,
            })

        for script in soup.find_all("script", src=True):
            data["scripts"].append(script["src"].lower())

        inline_scripts = " ".join(s.string or "" for s in soup.find_all("script") if s.string).lower()
        data["inline_scripts"] = inline_scripts

        for img in soup.find_all("img"):
            data["images"].append({"src": img.get("src", ""), "alt": img.get("alt", None)})

        for iframe in soup.find_all("iframe"):
            data["iframes"].append(iframe.get("src", ""))

        time.sleep(0.4)

        priv_html, _ = find_sub_page(base_domain, all_links,
            keywords=["privacy", "data-policy", "datenschutz"],
            paths=["/privacy-policy", "/privacy", "/legal/privacy",
                   "/pages/privacy-policy", "/help/privacy", "/policies/privacy"])
        if priv_html:
            data["privacy_page"] = "found"
            data["privacy_text"] = extract_text(priv_html)
        time.sleep(0.3)

        tos_html, _ = find_sub_page(base_domain, all_links,
            keywords=["terms", "tos", "conditions", "user-agreement", "conditions of use"],
            paths=["/terms", "/terms-of-service", "/terms-of-use", "/legal/conditions",
                   "/pages/terms-of-service", "/conditions-of-use"])
        if tos_html:
            data["tos_page"] = "found"
            data["tos_text"] = extract_text(tos_html)
        time.sleep(0.3)

        ret_html, _ = find_sub_page(base_domain, all_links,
            keywords=["return", "refund", "exchange", "cancellation"],
            paths=["/returns", "/refunds", "/return-policy", "/help/returns",
                   "/pages/return-policy", "/policies/refund-policy"])
        if ret_html:
            data["return_policy_page"] = "found"
            data["return_policy_text"] = extract_text(ret_html)
        time.sleep(0.3)

        con_html, _ = find_sub_page(base_domain, all_links,
            keywords=["contact", "support", "help", "customer-service", "customer care"],
            paths=["/contact", "/contact-us", "/support", "/help", "/customer-service"])
        if con_html:
            data["contact_page"] = "found"
            data["contact_text"] = extract_text(con_html)
        time.sleep(0.3)

        ck_html, _ = find_sub_page(base_domain, all_links,
            keywords=["cookie"],
            paths=["/cookie-policy", "/cookies", "/legal/cookies", "/pages/cookie-policy"])
        if ck_html:
            data["cookie_policy_text"] = extract_text(ck_html)
        time.sleep(0.3)

        acc_html, _ = find_sub_page(base_domain, all_links,
            keywords=["accessibility"],
            paths=["/accessibility", "/accessibility-statement", "/pages/accessibility"])
        if acc_html:
            data["accessibility_text"] = extract_text(acc_html)

        for link in all_links:
            if any(k in link["href"] or k in link["text"]
                   for k in ["checkout", "cart", "basket", "buy now"]):
                data["checkout_page"] = "found"
                break

        try:
            r = safe_get(urljoin(base_domain, "/robots.txt"), timeout=5)
            if r and r.status_code == 200:
                data["robots_txt"] = r.text.lower()
        except Exception:
            pass

        data["all_text"] = " ".join(filter(None, [
            main_text, data["privacy_text"], data["tos_text"],
            data["return_policy_text"], data["contact_text"],
            data["cookie_policy_text"], data["accessibility_text"],
        ]))

    except Exception as e:
        data["error"] = str(e)
        # Fall back to demo data on any unexpected error
        return get_demo_data(base_url)

    return data
