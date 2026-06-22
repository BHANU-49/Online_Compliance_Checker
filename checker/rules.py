"""
Compliance Rules Engine — v2 (Fixed)
Uses full multi-page crawl data for accurate results.
Checks: GDPR, PCI-DSS, CCPA, Cookie Law, WCAG, Consumer Rights, Security Headers
"""
import re


def run_all_checks(url, data):
    checks = []
    checks += check_ssl(data)
    checks += check_privacy_policy(data)
    checks += check_cookie_consent(data)
    checks += check_gdpr(data)
    checks += check_pci_dss(data)
    checks += check_accessibility(data)
    checks += check_consumer_rights(data)
    checks += check_security_headers(data)
    checks += check_contact_info(data)
    checks += check_content_policy(data)

    passed   = [c for c in checks if c["status"] == "pass"]
    failed   = [c for c in checks if c["status"] == "fail"]
    warnings = [c for c in checks if c["status"] == "warning"]
    total    = len(checks)
    score    = int((len(passed) / total) * 100) if total else 0

    if score >= 80:   risk, risk_color = "Low",    "green"
    elif score >= 50: risk, risk_color = "Medium", "orange"
    else:             risk, risk_color = "High",   "red"

    categories = {}
    for c in checks:
        cat = c["category"]
        if cat not in categories:
            categories[cat] = {"pass": 0, "fail": 0, "warning": 0, "checks": []}
        categories[cat][c["status"]] += 1
        categories[cat]["checks"].append(c)

    return {
        "score": score, "risk": risk, "risk_color": risk_color,
        "total_checks": total, "passed": len(passed),
        "failed": len(failed), "warnings": len(warnings),
        "checks": checks, "categories": categories,
        "passed_list": passed, "failed_list": failed, "warning_list": warnings,
    }


def make_check(category, name, status, message, recommendation="", severity="medium"):
    return {"category": category, "name": name, "status": status,
            "message": message, "recommendation": recommendation, "severity": severity}


def any_in(text, keywords):
    return any(k in text for k in keywords)


# ─────────────────────────────────────────────────────────
# 1. SSL / HTTPS
# ─────────────────────────────────────────────────────────
def check_ssl(data):
    if data.get("ssl"):
        return [make_check("Security", "HTTPS / SSL Certificate", "pass",
                           "Site uses HTTPS — all data in transit is encrypted.", severity="high")]
    return [make_check("Security", "HTTPS / SSL Certificate", "fail",
                       "Site does NOT use HTTPS. Customer data is transmitted insecurely.",
                       "Obtain an SSL certificate (e.g., Let's Encrypt) and redirect all HTTP → HTTPS.", severity="high")]


# ─────────────────────────────────────────────────────────
# 2. Privacy Policy  (check privacy sub-page text, not just homepage)
# ─────────────────────────────────────────────────────────
def check_privacy_policy(data):
    checks = []
    privacy_found = data.get("privacy_page") == "found"
    # Also accept if homepage links to or mentions a privacy policy
    homepage = data.get("text", "")
    links = data.get("links", [])
    has_privacy_link = any(
        any(k in l.get("href","") or k in l.get("text","")
            for k in ["privacy", "data-policy", "privacy-policy"])
        for l in links
    )
    if not privacy_found and not has_privacy_link:
        if any_in(homepage, ["privacy policy", "privacy notice", "data protection policy"]):
            privacy_found = True  # text on page counts

    # Use privacy page content if available, else fall back to all_text
    priv_text = data.get("privacy_text", "") or data.get("all_text", "")

    if privacy_found or has_privacy_link:
        checks.append(make_check("GDPR / Privacy", "Privacy Policy Page", "pass",
                                 "A privacy policy page is present and linked.", severity="high"))
        clauses = {
            "Data Collection Disclosure":
                ["we collect", "information we collect", "data we collect",
                 "personal information", "personal data we", "types of data"],
            "Third-Party Data Sharing":
                ["third party", "third-party", "share your", "we share", "partners",
                 "service providers", "third parties"],
            "User Rights (Access / Deletion)":
                ["your rights", "right to access", "right to erasure", "right to deletion",
                 "right to correct", "data subject rights", "opt-out", "opt out",
                 "request your data", "delete your account"],
            "Data Protection Contact":
                ["contact us", "dpo", "data protection officer", "privacy@",
                 "grievance", "nodal officer"],
            "Data Retention Policy":
                ["retain", "retention", "how long", "storage period",
                 "keep your data", "data is stored"],
        }
        for clause_name, keywords in clauses.items():
            if any_in(priv_text, keywords):
                checks.append(make_check("GDPR / Privacy", clause_name, "pass",
                                         f"Privacy policy addresses {clause_name.lower()}."))
            else:
                checks.append(make_check("GDPR / Privacy", clause_name, "warning",
                                         f"Privacy policy may not clearly address {clause_name.lower()}.",
                                         f"Add a dedicated section about {clause_name.lower()} in your privacy policy."))
    else:
        checks.append(make_check("GDPR / Privacy", "Privacy Policy Page", "fail",
                                 "No privacy policy page detected. Legally required in most jurisdictions.",
                                 "Create a /privacy-policy page and link it clearly in your site footer.", severity="high"))
    return checks


# ─────────────────────────────────────────────────────────
# 3. Cookie Consent  (check HTML, scripts, inline JS, cookie policy page)
# ─────────────────────────────────────────────────────────
def check_cookie_consent(data):
    checks = []
    text          = data.get("text", "")
    html          = data.get("html", "").lower()
    scripts       = " ".join(data.get("scripts", []))
    inline        = data.get("inline_scripts", "")
    cookie_page   = data.get("cookie_policy_text", "")
    all_text      = data.get("all_text", "")

    combined = " ".join([text, html, scripts, inline, cookie_page])

    # Popular consent managers + generic patterns
    consent_signals = [
        "cookieconsent", "cookie-consent", "cookie consent",
        "onetrust", "cookiebot", "trustarc", "usercentrics",
        "quantcast", "iubenda", "cookie control",
        "cookie law", "accept cookies", "accept all cookies",
        "manage cookies", "cookie preferences", "cookie settings",
        "we use cookies", "this site uses cookies",
        "gdpr-cookie", "cc-window", "cky-consent",
    ]
    found_consent = any_in(combined, consent_signals)
    has_cookies = len(data.get("cookies", [])) > 0

    if found_consent:
        checks.append(make_check("Cookie Law", "Cookie Consent Banner", "pass",
                                 "Cookie consent mechanism detected on the site.", severity="high"))
    elif has_cookies:
        checks.append(make_check("Cookie Law", "Cookie Consent Banner", "warning",
                                 "Cookies are being set; consent banner not confirmed (may be JS-rendered).",
                                 "Ensure a cookie consent banner is shown before setting non-essential cookies."))
    else:
        checks.append(make_check("Cookie Law", "Cookie Consent Banner", "warning",
                                 "Could not confirm cookie consent mechanism (may be JS-rendered).",
                                 "Use a consent manager (Cookiebot, CookieYes, OneTrust) to manage cookie consent."))

    # Cookie policy page
    if cookie_page or any_in(all_text, ["cookie policy", "cookie notice", "types of cookies"]):
        checks.append(make_check("Cookie Law", "Cookie Policy", "pass",
                                 "Cookie policy content found."))
    else:
        checks.append(make_check("Cookie Law", "Cookie Policy", "warning",
                                 "No dedicated cookie policy found.",
                                 "Create a cookie policy page listing all cookies used and their purpose."))
    return checks


# ─────────────────────────────────────────────────────────
# 4. GDPR Specific
# ─────────────────────────────────────────────────────────
def check_gdpr(data):
    checks = []
    all_text = data.get("all_text", "")
    forms    = data.get("forms", [])

    # Marketing consent on email sign-up forms
    email_forms = [f for f in forms if f.get("has_email")]
    if email_forms:
        if any_in(all_text, ["consent", "i agree", "opt-in", "opt in", "subscribe", "agree to receive"]):
            checks.append(make_check("GDPR / Privacy", "Marketing Consent Checkbox", "pass",
                                     "Consent language found near email forms."))
        else:
            checks.append(make_check("GDPR / Privacy", "Marketing Consent Checkbox", "warning",
                                     "Email forms found but explicit marketing consent not confirmed.",
                                     "Add an unchecked opt-in checkbox for marketing emails on signup forms."))

    # Lawful basis for processing
    if any_in(all_text, ["lawful basis", "legal basis", "legitimate interest",
                          "consent", "contractual necessity", "legal obligation"]):
        checks.append(make_check("GDPR / Privacy", "Lawful Basis for Processing", "pass",
                                 "Lawful basis for data processing is referenced."))
    else:
        checks.append(make_check("GDPR / Privacy", "Lawful Basis for Processing", "warning",
                                 "No explicit lawful basis for data processing found.",
                                 "State the lawful basis for processing personal data under GDPR Art. 6."))

    # Data breach notification
    if any_in(all_text, ["data breach", "breach notification", "security incident",
                          "notify you", "inform you of"]):
        checks.append(make_check("GDPR / Privacy", "Data Breach Notification Policy", "pass",
                                 "Data breach notification policy referenced."))
    else:
        checks.append(make_check("GDPR / Privacy", "Data Breach Notification Policy", "warning",
                                 "No data breach notification policy found.",
                                 "Add a section explaining how and when you notify users of data breaches (GDPR Art. 33/34)."))

    # International transfers
    if any_in(all_text, ["international transfer", "transfer your data", "outside your country",
                          "cross-border", "third country", "standard contractual clauses",
                          "data transfer", "transferred to"]):
        checks.append(make_check("GDPR / Privacy", "International Data Transfer", "pass",
                                 "International data transfer disclosure found."))
    else:
        checks.append(make_check("GDPR / Privacy", "International Data Transfer", "warning",
                                 "No international data transfer disclosure found.",
                                 "If you transfer data internationally, disclose this and the safeguards in place."))
    return checks


# ─────────────────────────────────────────────────────────
# 5. PCI-DSS (Payment Security)
# ─────────────────────────────────────────────────────────
def check_pci_dss(data):
    checks = []
    all_text  = data.get("all_text", "")
    scripts   = " ".join(data.get("scripts", []))
    inline    = data.get("inline_scripts", "")
    html      = data.get("html", "").lower()
    ssl       = data.get("ssl", False)
    checkout  = data.get("checkout_page") == "found"

    combined = " ".join([all_text, scripts, inline, html])

    # Trusted payment processors — expanded list including Indian gateways
    trusted_processors = [
        "stripe", "paypal", "braintree", "square", "authorize.net",
        "adyen", "worldpay", "checkout.com", "2checkout", "sagepay",
        # Indian gateways
        "razorpay", "paytm", "phonepe", "payu", "ccavenue",
        "billdesk", "instamojo", "cashfree", "juspay",
        # Buy now pay later
        "klarna", "afterpay", "affirm", "zip", "laybuy",
        # Big platform wallets
        "amazon pay", "google pay", "apple pay", "samsung pay",
        "gpay", "bhim", "upi",
    ]
    found_processors = [p for p in trusted_processors if p in combined]

    if found_processors:
        checks.append(make_check("PCI-DSS", "Trusted Payment Processor", "pass",
                                 f"Certified payment processor(s) detected: {', '.join(list(set(found_processors))[:5])}.",
                                 severity="high"))
    elif checkout:
        checks.append(make_check("PCI-DSS", "Trusted Payment Processor", "warning",
                                 "Checkout found but no recognised payment gateway detected (may be dynamically loaded).",
                                 "Use a PCI-DSS certified gateway (Stripe, Razorpay, PayPal, etc.)."))
    else:
        checks.append(make_check("PCI-DSS", "Trusted Payment Processor", "warning",
                                 "No payment processor detected from main page scan.",
                                 "Ensure you use a PCI-DSS certified payment gateway."))

    # HTTPS on checkout
    if ssl:
        checks.append(make_check("PCI-DSS", "Secure Checkout (HTTPS)", "pass",
                                 "Site uses HTTPS — payment data is protected in transit.", severity="high"))
    else:
        checks.append(make_check("PCI-DSS", "Secure Checkout (HTTPS)", "fail",
                                 "Site is NOT on HTTPS — payment data is exposed.",
                                 "Enable HTTPS. Critical PCI-DSS requirement.", severity="high"))

    # Raw card data inputs — should NOT be on own server
    raw_card = any_in(html, ["name=\"cardnumber\"", "name=\"card-number\"",
                              "id=\"card-number\"", "name=\"cvv\"", "name=\"cvc\"",
                              "id=\"cvv\"", "type=\"number\" placeholder=\"card"])
    if raw_card:
        checks.append(make_check("PCI-DSS", "Raw Card Data on Server", "fail",
                                 "Raw credit card input fields detected on the page — card data may pass through your server.",
                                 "Use payment SDK tokenization (Stripe Elements, Razorpay SDK) so card data never touches your server.",
                                 severity="high"))
    else:
        checks.append(make_check("PCI-DSS", "Raw Card Data on Server", "pass",
                                 "No raw card input fields detected — payment data appears to be handled by a third-party SDK."))

    # PCI compliance statement
    if any_in(all_text, ["pci dss", "pci-dss", "pci compliant", "payment card industry"]):
        checks.append(make_check("PCI-DSS", "PCI-DSS Compliance Statement", "pass",
                                 "PCI-DSS compliance is stated in site documentation."))
    else:
        checks.append(make_check("PCI-DSS", "PCI-DSS Compliance Statement", "warning",
                                 "No PCI-DSS compliance statement found.",
                                 "Add a brief PCI-DSS compliance statement in your security or payment policy page."))
    return checks


# ─────────────────────────────────────────────────────────
# 6. Accessibility (WCAG 2.1)
# ─────────────────────────────────────────────────────────
def check_accessibility(data):
    checks = []
    html     = data.get("html", "")
    images   = data.get("images", [])
    all_text = data.get("all_text", "")
    acc_text = data.get("accessibility_text", "")

    # Alt text — only flag images that have alt=None (attribute missing entirely)
    imgs_missing_alt = [i for i in images if i.get("alt") is None]
    imgs_empty_alt   = [i for i in images if i.get("alt") == ""]  # decorative — acceptable
    total_imgs       = len(images)

    if total_imgs > 0:
        missing_ratio = len(imgs_missing_alt) / total_imgs
        if missing_ratio == 0:
            checks.append(make_check("Accessibility", "Image Alt Text", "pass",
                                     f"All {total_imgs} images have alt attributes (including decorative ones)."))
        elif missing_ratio < 0.25:
            checks.append(make_check("Accessibility", "Image Alt Text", "warning",
                                     f"{len(imgs_missing_alt)} of {total_imgs} images are missing alt attributes.",
                                     "Add descriptive alt text to all meaningful images. Use alt='' for decorative images."))
        else:
            checks.append(make_check("Accessibility", "Image Alt Text", "fail",
                                     f"{len(imgs_missing_alt)} of {total_imgs} images missing alt attributes ({int(missing_ratio*100)}%).",
                                     "Add alt attributes to all images. Required for WCAG 2.1 Level AA."))

    # HTML lang attribute
    lang_match = re.search(r'<html[^>]+lang\s*=\s*["\'][^"\']+["\']', html, re.IGNORECASE)
    if lang_match:
        checks.append(make_check("Accessibility", "HTML Language Attribute", "pass",
                                 "HTML lang attribute is correctly set."))
    else:
        checks.append(make_check("Accessibility", "HTML Language Attribute", "warning",
                                 "No lang attribute on <html> element.",
                                 "Add lang='en' (or appropriate language code) to your <html> tag."))

    # Viewport meta (mobile responsiveness)
    if re.search(r'<meta[^>]+name=["\']viewport["\']', html, re.IGNORECASE):
        checks.append(make_check("Accessibility", "Mobile Viewport Meta", "pass",
                                 "Viewport meta tag found — site supports mobile devices."))
    else:
        checks.append(make_check("Accessibility", "Mobile Viewport Meta", "fail",
                                 "No viewport meta tag found.",
                                 "Add <meta name='viewport' content='width=device-width, initial-scale=1'>."))

    # Skip navigation link
    if re.search(r'skip.{0,30}(nav|main|content)', html, re.IGNORECASE):
        checks.append(make_check("Accessibility", "Skip Navigation Link", "pass",
                                 "Skip navigation link found — keyboard navigation supported."))
    else:
        checks.append(make_check("Accessibility", "Skip Navigation Link", "warning",
                                 "No skip navigation link found.",
                                 "Add a 'Skip to main content' link as the first focusable element."))

    # Accessibility statement
    if acc_text or any_in(all_text, ["accessibility statement", "wcag", "ada compliant",
                                      "persons with disabilities", "assistive technology"]):
        checks.append(make_check("Accessibility", "Accessibility Statement", "pass",
                                 "Accessibility statement or WCAG reference found."))
    else:
        checks.append(make_check("Accessibility", "Accessibility Statement", "warning",
                                 "No accessibility statement found.",
                                 "Publish an accessibility statement declaring your WCAG conformance level."))
    return checks


# ─────────────────────────────────────────────────────────
# 7. Consumer Rights  (use return_policy_text + tos_text)
# ─────────────────────────────────────────────────────────
def check_consumer_rights(data):
    checks = []
    all_text   = data.get("all_text", "")
    ret_text   = data.get("return_policy_text", "")
    tos_text   = data.get("tos_text", "")
    links      = data.get("links", [])

    # 1. Return/Refund Policy
    ret_found = (data.get("return_policy_page") == "found" or
                 any_in(all_text, ["return policy", "refund policy", "returns & refunds",
                                    "easy returns", "free returns", "30-day return",
                                    "return within", "money back guarantee", "cancellation policy"]))
    if ret_found:
        checks.append(make_check("Consumer Rights", "Refund / Return Policy", "pass",
                                 "Return and refund policy found.", severity="high"))
    else:
        checks.append(make_check("Consumer Rights", "Refund / Return Policy", "fail",
                                 "No return or refund policy found.",
                                 "Add a clear return/refund policy page and link it in the footer.", severity="high"))

    # 2. Shipping Information
    ship_found = any_in(all_text, ["shipping", "delivery", "dispatch", "estimated delivery",
                                    "free shipping", "standard delivery", "express delivery",
                                    "shipping policy", "shipping charges"])
    if ship_found:
        checks.append(make_check("Consumer Rights", "Shipping Information", "pass",
                                 "Shipping/delivery information found."))
    else:
        checks.append(make_check("Consumer Rights", "Shipping Information", "warning",
                                 "No shipping information found.",
                                 "Add a shipping information page explaining delivery times and costs."))

    # 3. Terms & Conditions
    tos_found = (data.get("tos_page") == "found" or
                 any_in(all_text, ["terms and conditions", "terms of service", "terms of use",
                                    "conditions of use", "user agreement", "terms & conditions",
                                    "conditions of sale"]))
    if tos_found:
        checks.append(make_check("Consumer Rights", "Terms & Conditions", "pass",
                                 "Terms and conditions found.", severity="high"))
    else:
        checks.append(make_check("Consumer Rights", "Terms & Conditions", "fail",
                                 "No terms and conditions page detected.",
                                 "Create a terms & conditions page and link it in your footer.", severity="high"))

    # 4. Pricing Transparency
    price_found = any_in(all_text, ["price", "pricing", "₹", "$", "£", "€", "cost",
                                     "inclusive of tax", "excluding tax", "all prices",
                                     "total price", "mrp", "inclusive of all taxes"])
    if price_found:
        checks.append(make_check("Consumer Rights", "Pricing Transparency", "pass",
                                 "Pricing information is visible on the site."))
    else:
        checks.append(make_check("Consumer Rights", "Pricing Transparency", "warning",
                                 "No clear pricing information found.",
                                 "Ensure prices including applicable taxes are clearly displayed."))

    # 5. Warranty Information
    warranty_found = any_in(all_text, ["warranty", "guarantee", "manufacturer warranty",
                                        "product warranty", "1 year warranty", "2 year warranty"])
    if warranty_found:
        checks.append(make_check("Consumer Rights", "Warranty Information", "pass",
                                 "Warranty information found."))
    else:
        checks.append(make_check("Consumer Rights", "Warranty Information", "warning",
                                 "No warranty information found.",
                                 "Mention applicable product warranties to meet consumer protection requirements."))

    # 6. Cancellation Policy
    cancel_found = any_in(all_text, ["cancellation", "cancel order", "cancel your order",
                                      "how to cancel", "order cancellation"])
    if cancel_found:
        checks.append(make_check("Consumer Rights", "Cancellation Policy", "pass",
                                 "Cancellation policy found."))
    else:
        checks.append(make_check("Consumer Rights", "Cancellation Policy", "warning",
                                 "No cancellation policy found.",
                                 "Add a clear order cancellation policy."))

    # 7. 14-day / 30-day return right
    day_return = any_in(all_text, ["14 day", "14-day", "fourteen day", "30 day",
                                    "30-day", "thirty day", "within 30 days",
                                    "within 14 days", "7 day", "7-day"])
    if day_return:
        checks.append(make_check("Consumer Rights", "Return Window Stated", "pass",
                                 "Explicit return window (e.g. 14-day / 30-day) is mentioned."))
    else:
        checks.append(make_check("Consumer Rights", "Return Window Stated", "warning",
                                 "No explicit return window (e.g. 14-day) stated.",
                                 "Clearly state the return window in your returns policy."))
    return checks


# ─────────────────────────────────────────────────────────
# 8. Security Headers
# ─────────────────────────────────────────────────────────
def check_security_headers(data):
    checks = []
    headers = {k.lower(): v for k, v in data.get("headers", {}).items()}

    security_headers = {
        "Content-Security-Policy":    ("content-security-policy",    "Prevents XSS and data injection attacks."),
        "X-Frame-Options":            ("x-frame-options",            "Prevents clickjacking attacks."),
        "X-Content-Type-Options":     ("x-content-type-options",     "Prevents MIME-type sniffing."),
        "Strict-Transport-Security":  ("strict-transport-security",  "Enforces HTTPS — prevents downgrade attacks."),
        "Referrer-Policy":            ("referrer-policy",            "Controls what referrer info is shared."),
        "Permissions-Policy":         ("permissions-policy",         "Controls browser feature access (camera, mic, etc.)."),
    }

    for display_name, (header_key, desc) in security_headers.items():
        if header_key in headers:
            checks.append(make_check("Security", f"{display_name} Header", "pass",
                                     f"{display_name} is set. {desc}"))
        else:
            checks.append(make_check("Security", f"{display_name} Header", "warning",
                                     f"{display_name} header is missing.",
                                     f"Add '{display_name}' to your HTTP response headers. {desc}"))
    return checks


# ─────────────────────────────────────────────────────────
# 9. Contact Information  (check contact page + homepage + all_text)
# ─────────────────────────────────────────────────────────
def check_contact_info(data):
    checks = []
    all_text     = data.get("all_text", "")
    contact_text = data.get("contact_text", "")
    combined     = all_text + " " + contact_text

    # Email — look in all_text + contact page
    has_email = bool(re.search(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", combined))
    if has_email:
        checks.append(make_check("Consumer Rights", "Contact Email", "pass",
                                 "A contact email address is available on the site."))
    else:
        checks.append(make_check("Consumer Rights", "Contact Email", "warning",
                                 "No contact email found.",
                                 "Display a contact email address. Required by many consumer protection laws."))

    # Phone number — broad pattern
    has_phone = bool(re.search(
        r"(\+?\d[\d\s\-().]{7,}\d)", combined))
    if has_phone:
        checks.append(make_check("Consumer Rights", "Contact Phone Number", "pass",
                                 "A contact phone number is available."))
    else:
        checks.append(make_check("Consumer Rights", "Contact Phone Number", "warning",
                                 "No phone number found.",
                                 "Add a customer support phone number."))

    # Business address or contact page
    has_address = any_in(combined, ["address", "street", "city", "zip", "postcode",
                                     "po box", "registered office", "corporate office",
                                     "mumbai", "delhi", "bangalore", "hyderabad",
                                     "seattle", "new york", "london"])
    contact_page = data.get("contact_page") == "found"
    if has_address or contact_page:
        checks.append(make_check("Consumer Rights", "Business Address / Contact Page", "pass",
                                 "Business address or contact page found."))
    else:
        checks.append(make_check("Consumer Rights", "Business Address / Contact Page", "warning",
                                 "No business address or contact page detected.",
                                 "Display your registered business address."))
    return checks


# ─────────────────────────────────────────────────────────
# 10. Content Policy
# ─────────────────────────────────────────────────────────
def check_content_policy(data):
    checks = []
    all_text = data.get("all_text", "")
    html     = data.get("html", "").lower()

    # Age restriction
    age_restricted = any_in(all_text, ["alcohol", "tobacco", "gambling", "adult content",
                                        "18+", "age restricted", "liquor"])
    age_gate       = any_in(all_text + html, ["age verification", "verify your age",
                                               "are you 18", "confirm your age",
                                               "age-gate", "age gate", "date of birth"])
    if age_restricted and not age_gate:
        checks.append(make_check("Content Policy", "Age Verification Gate", "fail",
                                 "Age-restricted products detected but no age verification found.",
                                 "Implement an age gate before displaying restricted content.", severity="high"))
    else:
        checks.append(make_check("Content Policy", "Age Verification Gate", "pass",
                                 "No unprotected age-restricted content detected."))

    # Misleading claims — only flag very obvious ones
    misleading_strict = ["100% guaranteed cure", "miracle results", "instant results guaranteed",
                          "no side effects guaranteed", "clinically proven to cure"]
    found_misleading = [m for m in misleading_strict if m in all_text]
    if found_misleading:
        checks.append(make_check("Content Policy", "Misleading Claims", "warning",
                                 f"Potentially misleading claims detected: {', '.join(found_misleading)}",
                                 "Review product claims against advertising standards."))
    else:
        checks.append(make_check("Content Policy", "Misleading Claims", "pass",
                                 "No obviously misleading product claims detected."))

    # Grievance / dispute mechanism (important for India, EU)
    if any_in(all_text, ["grievance", "dispute", "escalation", "complaint",
                           "nodal officer", "appellate", "ombudsman", "raise a complaint"]):
        checks.append(make_check("Content Policy", "Grievance / Dispute Mechanism", "pass",
                                 "Grievance or dispute resolution mechanism found."))
    else:
        checks.append(make_check("Content Policy", "Grievance / Dispute Mechanism", "warning",
                                 "No grievance or dispute resolution mechanism found.",
                                 "Add a grievance officer contact and dispute resolution process (required under Indian IT Rules 2021 and EU DSA)."))

    # Seller information transparency (marketplace)
    if any_in(all_text, ["seller", "third-party seller", "sold by", "fulfilled by",
                           "marketplace", "merchant"]):
        checks.append(make_check("Content Policy", "Seller Transparency", "pass",
                                 "Seller/merchant identification information found (marketplace transparency)."))
    else:
        checks.append(make_check("Content Policy", "Seller Transparency", "warning",
                                 "No seller transparency information found.",
                                 "Clearly identify sellers/merchants on product pages as required by consumer protection laws."))
    return checks
