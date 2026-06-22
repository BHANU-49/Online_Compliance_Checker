# 🛡️ ComplianceIQ — Automated Compliance Checker for E-Commerce

An automated compliance checker that scans e-commerce websites against:
- ✅ GDPR / Privacy Law
- ✅ PCI-DSS (Payment Security)
- ✅ Cookie Consent Law
- ✅ WCAG Accessibility
- ✅ Consumer Rights (EU/UK/US)
- ✅ Security Headers
- ✅ SSL/HTTPS

---

## 📁 Project Structure

```
compliance_checker/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── checker/
│   ├── __init__.py
│   ├── crawler.py          # Website crawler
│   ├── rules.py            # Compliance rules engine (50+ checks)
│   └── report.py           # PDF report generator
├── templates/
│   └── index.html          # Beautiful UI
└── reports/                # Generated PDF reports (auto-created)
```

---

## 🚀 Steps to Run

### Step 1: Install Python
Make sure Python 3.9+ is installed.
```bash
python --version
```

### Step 2: Create Virtual Environment (Recommended)
```bash
cd compliance_checker
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the App
```bash
python app.py
```

### Step 5: Open in Browser
Go to: **http://127.0.0.1:5000**

---

## 🎯 How to Use

1. Enter any e-commerce website URL (e.g., `https://example-shop.com`)
2. Click **▶ Run Scan**
3. Wait 10-20 seconds for the scan to complete
4. View your compliance score, risk level, and detailed checks
5. Click **📄 Download PDF Report** to get a full audit report

---

## 📊 What It Checks (50+ Rules)

| Category | Checks |
|---|---|
| Security | HTTPS/SSL, Security Headers (CSP, HSTS, X-Frame-Options, etc.) |
| GDPR / Privacy | Privacy policy, user rights, consent, GDPR acknowledgement |
| Cookie Law | Cookie banner, cookie policy, consent mechanism |
| PCI-DSS | Trusted payment processor, secure checkout, raw card data |
| Accessibility | Alt text, lang attribute, viewport, skip nav |
| Consumer Rights | Return policy, T&C, refund, contact info, 14-day right |
| Content Policy | Age gates, misleading claims, accessibility statement |

---

## 📄 PDF Reports

PDF reports are automatically generated and saved in the `reports/` folder.
Each scan gets a unique ID and downloadable PDF.

---

## ⚠️ Disclaimer

This tool is for informational purposes only. Results should not be considered legal advice. Always consult a qualified legal professional for binding compliance guidance.
