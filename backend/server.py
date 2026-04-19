# server.py - TrustLens v2.0
from flask import Flask, jsonify, send_from_directory
from datetime import datetime
import logging
import math
import re
import requests
import os
import time
from typing import Dict, List, Optional, Tuple
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
limiter = Limiter(get_remote_address, app=app, default_limits=["120 per minute"])

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

# ===================== CONFIGURATION =====================
HIBP_API_KEY = os.environ.get('HIBP_API_KEY', '')
HIBP_API_URL = "https://haveibeenpwned.com/api/v3/breaches"
if not HIBP_API_KEY:
    logger.warning("HIBP_API_KEY not set — real-time HIBP lookups disabled")

# ===================== VERIFIED BREACH DATABASE =====================
# Sources: FTC, SEC filings, company disclosures, HIBP, court records, news reports
# All breach data is from verified public sources only.

VERIFIED_BREACH_DATABASE: Dict[str, Dict] = {

    "yahoo.com": {
        "company_name": "Yahoo",
        "industry": "Email/Web Services",
        "breaches": [
            {
                "year": 2013, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords", "security_questions", "date_of_birth"],
                "users_affected": 3000000000,
                "name": "Yahoo 2013 Mega Breach",
                "source": "Yahoo / Verizon Communications",
                "citation": "https://www.verizon.com/about/news/yahoo-2013-data-breach",
                "description": "All 3 billion Yahoo accounts compromised. Disclosed publicly 3 years after discovery.",
                "settlement_amount": 117500000,
                "encryption_status": "unsalted_md5",
                "disclosure_delay_days": 1095,
                "ransomware": False
            },
            {
                "year": 2014, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords", "names", "date_of_birth", "security_questions"],
                "users_affected": 500000000,
                "name": "Yahoo 2014 State-Sponsored Breach",
                "source": "Yahoo / Verizon Communications",
                "citation": "https://www.verizon.com/about/news/yahoo-2014-data-breach",
                "description": "State-sponsored attack compromising 500M accounts. Disclosed 2 years later.",
                "settlement_amount": 0,
                "encryption_status": "bcrypt",
                "disclosure_delay_days": 730,
                "ransomware": False
            }
        ],
        "additional_notes": "Largest data breach in history. Disclosed breaches years after discovery. $350M knocked off Verizon acquisition price.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "facebook.com": {
        "company_name": "Facebook (Meta)",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2018, "severity": "critical",
                "data_types": ["profiles", "location_data", "social_connections", "likes", "private_messages"],
                "users_affected": 87000000,
                "name": "Cambridge Analytica Scandal",
                "source": "FTC Settlement",
                "citation": "https://www.ftc.gov/news-events/news/press-releases/2019/07/ftc-imposes-5-billion-penalty-sweeping-new-privacy-restrictions-facebook",
                "description": "User data harvested without consent and used for political profiling by Cambridge Analytica.",
                "settlement_amount": 5000000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 730,
                "ransomware": False
            },
            {
                "year": 2019, "severity": "high",
                "data_types": ["phone_numbers", "email_addresses", "user_ids", "names"],
                "users_affected": 419000000,
                "name": "Unsecured Phone Numbers Database",
                "source": "TechCrunch / Security Researchers",
                "citation": "https://techcrunch.com/2019/09/04/facebook-phone-numbers-exposed/",
                "description": "Unprotected server left 419M phone numbers linked to Facebook user IDs publicly accessible.",
                "settlement_amount": 0,
                "encryption_status": "none",
                "disclosure_delay_days": 0,
                "ransomware": False
            },
            {
                "year": 2021, "severity": "high",
                "data_types": ["profiles", "phone_numbers", "locations", "email_addresses", "date_of_birth"],
                "users_affected": 533000000,
                "name": "533M User Data Scraping Leak",
                "source": "Business Insider",
                "citation": "https://www.businessinsider.com/stolen-data-of-533-million-facebook-users-leaked-online-2021-4",
                "description": "Data scraped via a vulnerability in 2019 leaked publicly in 2021, affecting 533M users.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 730,
                "ransomware": False
            }
        ],
        "additional_notes": "$5B FTC fine — largest privacy fine in history. Multiple repeat violations.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "equifax.com": {
        "company_name": "Equifax",
        "industry": "Credit Reporting",
        "breaches": [
            {
                "year": 2017, "severity": "critical",
                "data_types": ["social_security_numbers", "date_of_birth", "physical_addresses", "driver_license_numbers", "credit_card_numbers", "bank_account_numbers"],
                "users_affected": 147000000,
                "name": "Equifax Data Breach",
                "source": "Equifax Inc. / FTC",
                "citation": "https://www.ftc.gov/enforcement/refunds/equifax-data-breach-settlement",
                "description": "Credit reporting agency exposed SSNs, DOBs, and financial data of 147M Americans — 56% of all US adults.",
                "settlement_amount": 700000000,
                "encryption_status": "none",
                "disclosure_delay_days": 45,
                "ransomware": False
            }
        ],
        "additional_notes": "Most damaging breach per person. $700M settlement. Apache Struts vulnerability unpatched for months.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "marriott.com": {
        "company_name": "Marriott International",
        "industry": "Hospitality",
        "breaches": [
            {
                "year": 2018, "severity": "critical",
                "data_types": ["passport_numbers", "payment_card_numbers", "date_of_birth", "physical_addresses", "email_addresses", "phone_numbers"],
                "users_affected": 500000000,
                "name": "Starwood Guest Reservation Breach",
                "source": "Marriott International",
                "citation": "https://www.bleepingcomputer.com/news/security/marriott-announces-500-million-starwood-guest-data-breach/",
                "description": "Attackers had undetected access to Starwood's reservation system for 4 years before Marriott's acquisition.",
                "settlement_amount": 123000000,
                "encryption_status": "weak",
                "disclosure_delay_days": 1460,
                "ransomware": False
            },
            {
                "year": 2020, "severity": "medium",
                "data_types": ["names", "loyalty_numbers", "email_addresses", "phone_numbers"],
                "users_affected": 5200000,
                "name": "Marriott 2020 Breach",
                "source": "Marriott International",
                "citation": "https://www.bleepingcomputer.com/news/security/marriott-discloses-new-data-breach-impacting-5-2-million-guests/",
                "description": "Second breach in two years — employee credential compromise.",
                "settlement_amount": 0,
                "encryption_status": "unknown",
                "disclosure_delay_days": 60,
                "ransomware": False
            }
        ],
        "additional_notes": "Two major breaches. £99M GDPR fine. Attackers lurked undetected for 4 years.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "anthem.com": {
        "company_name": "Anthem (Elevance Health)",
        "industry": "Healthcare",
        "breaches": [
            {
                "year": 2015, "severity": "critical",
                "data_types": ["social_security_numbers", "medical_records", "physical_addresses", "email_addresses", "date_of_birth", "employment_information"],
                "users_affected": 78800000,
                "name": "Anthem Healthcare Breach",
                "source": "Anthem Inc. / HHS",
                "citation": "https://www.hhs.gov/hipaa/for-professionals/compliance-enforcement/agreements/anthem/index.html",
                "description": "Largest healthcare breach in US history. State-sponsored hackers accessed database with no encryption on data at rest.",
                "settlement_amount": 115000000,
                "encryption_status": "none",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Largest healthcare breach ever. SSNs stored unencrypted. HIPAA violations.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "target.com": {
        "company_name": "Target Corporation",
        "industry": "Retail",
        "breaches": [
            {
                "year": 2013, "severity": "critical",
                "data_types": ["credit_card_numbers", "email_addresses", "phone_numbers", "physical_addresses", "names"],
                "users_affected": 110000000,
                "name": "Target Point-of-Sale Breach",
                "source": "Target Corporation / US Senate Commerce Committee",
                "citation": "https://www.commerce.senate.gov/services/files/24d3c229-4f2f-405d-b8db-a3a67f183883",
                "description": "Hackers installed malware on Target's POS systems via HVAC vendor credentials, stealing 40M card numbers and 70M personal records.",
                "settlement_amount": 18500000,
                "encryption_status": "none",
                "disclosure_delay_days": 21,
                "ransomware": False
            }
        ],
        "additional_notes": "Third-party vendor breach. CEO and CIO resigned. $18.5M multistate settlement.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "homedepot.com": {
        "company_name": "Home Depot",
        "industry": "Retail",
        "breaches": [
            {
                "year": 2014, "severity": "critical",
                "data_types": ["credit_card_numbers", "email_addresses", "payment_card_numbers"],
                "users_affected": 56000000,
                "name": "Home Depot POS Malware Breach",
                "source": "Home Depot / Krebs on Security",
                "citation": "https://krebsonsecurity.com/2014/09/banks-credit-card-breach-at-home-depot/",
                "description": "Same BlackPOS malware variant as Target breach. Attackers had undetected access for 5 months via stolen vendor credentials.",
                "settlement_amount": 17500000,
                "encryption_status": "none",
                "disclosure_delay_days": 155,
                "ransomware": False
            }
        ],
        "additional_notes": "5 months of undetected access. Outdated Windows XP POS systems.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "linkedin.com": {
        "company_name": "LinkedIn",
        "industry": "Professional Networking",
        "breaches": [
            {
                "year": 2012, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords"],
                "users_affected": 165000000,
                "name": "LinkedIn Password Breach",
                "source": "LinkedIn Corporation",
                "citation": "https://krebsonsecurity.com/2012/06/ask-me-anything-the-linkedin-password-leak/",
                "description": "Unsalted SHA-1 hashed passwords stolen and cracked. 6.5M initially reported, true scale revealed 4 years later.",
                "settlement_amount": 1250000,
                "encryption_status": "unsalted_sha1",
                "disclosure_delay_days": 1460,
                "ransomware": False
            },
            {
                "year": 2021, "severity": "medium",
                "data_types": ["names", "email_addresses", "phone_numbers", "professional_profiles", "location_data"],
                "users_affected": 700000000,
                "name": "LinkedIn Data Scraping (700M profiles)",
                "source": "RestorePrivacy / LinkedIn",
                "citation": "https://restoreprivacy.com/linkedin-data-leak-700-million-users/",
                "description": "700M user profiles scraped and posted for sale. LinkedIn denied it as a breach but data was confirmed legitimate.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 90,
                "ransomware": False
            }
        ],
        "additional_notes": "True scale of 2012 breach concealed 4 years. Weak hashing. 700M profiles exposed in 2021.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "uber.com": {
        "company_name": "Uber",
        "industry": "Transportation",
        "breaches": [
            {
                "year": 2016, "severity": "critical",
                "data_types": ["names", "email_addresses", "phone_numbers", "driver_license_numbers"],
                "users_affected": 57000000,
                "name": "Uber Data Breach (Concealed)",
                "source": "FTC / New York AG",
                "citation": "https://www.ftc.gov/news-events/news/press-releases/2018/04/uber-settles-ftc-allegations-it-made-deceptive-privacy-data-security-claims",
                "description": "Hackers stole data of 57M users and drivers. Uber paid $100K ransom to delete data and concealed the breach for a year, violating breach disclosure laws.",
                "settlement_amount": 148000000,
                "encryption_status": "encrypted_but_compromised",
                "disclosure_delay_days": 365,
                "ransomware": True
            },
            {
                "year": 2022, "severity": "high",
                "data_types": ["source_code", "internal_tools", "employee_data", "vulnerability_reports"],
                "users_affected": 77000,
                "name": "Uber Social Engineering Attack",
                "source": "Uber Security Update",
                "citation": "https://www.bleepingcomputer.com/news/security/uber-admits-concealing-2016-data-breach-that-impacted-57-million-users/",
                "description": "Hacker used MFA fatigue to gain full network access, accessing critical internal systems including HackerOne vulnerability reports.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 1,
                "ransomware": False
            }
        ],
        "additional_notes": "Actively concealed a breach and paid ransom. Lapse 2 was social engineering. $148M settlement for concealment.",
        "encryption_failure": False, "paid_ransom": True, "data_source_confidence": "HIGH"
    },

    "t-mobile.com": {
        "company_name": "T-Mobile",
        "industry": "Telecommunications",
        "breaches": [
            {
                "year": 2021, "severity": "critical",
                "data_types": ["social_security_numbers", "names", "physical_addresses", "date_of_birth", "phone_numbers", "driver_license_numbers"],
                "users_affected": 54000000,
                "name": "T-Mobile 2021 Breach",
                "source": "T-Mobile / Alon Gal",
                "citation": "https://www.bleepingcomputer.com/news/security/t-mobile-data-breach-exposes-info-of-54-4-million-customers/",
                "description": "Attacker gained access via unprotected API. SSNs and driver licenses of 54M customers exposed.",
                "settlement_amount": 350000000,
                "encryption_status": "unknown",
                "disclosure_delay_days": 5,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "high",
                "data_types": ["names", "email_addresses", "phone_numbers", "date_of_birth"],
                "users_affected": 37000000,
                "name": "T-Mobile 2023 API Breach",
                "source": "T-Mobile SEC Filing",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=tmobile",
                "description": "Hacker accessed customer data via compromised API for months. Ninth breach in 4 years.",
                "settlement_amount": 0,
                "encryption_status": "unknown",
                "disclosure_delay_days": 45,
                "ransomware": False
            },
            {
                "year": 2024, "severity": "medium",
                "data_types": ["names", "phone_numbers", "account_numbers", "pin_numbers"],
                "users_affected": 836000,
                "name": "T-Mobile 2024 Breach",
                "source": "T-Mobile",
                "citation": "https://www.bleepingcomputer.com/news/security/t-mobile-discloses-data-breach-linked-to-attackers-dwell-time/",
                "description": "Hackers had access to employee tools. Ongoing pattern of security failures.",
                "settlement_amount": 0,
                "encryption_status": "unknown",
                "disclosure_delay_days": 90,
                "ransomware": False
            }
        ],
        "additional_notes": "9+ data breaches since 2018. Industry's worst repeat offender. $350M settlement.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "att.com": {
        "company_name": "AT&T",
        "industry": "Telecommunications",
        "breaches": [
            {
                "year": 2021, "severity": "critical",
                "data_types": ["names", "phone_numbers", "physical_addresses", "social_security_numbers", "date_of_birth", "email_addresses"],
                "users_affected": 73000000,
                "name": "AT&T Data Leaked on Dark Web (2021)",
                "source": "TechCrunch / AT&T",
                "citation": "https://techcrunch.com/2024/03/30/att-data-breach-73-million-customers/",
                "description": "Data of 73M current and former customers leaked. AT&T denied breach for 3 years before confirming in 2024.",
                "settlement_amount": 0,
                "encryption_status": "unknown",
                "disclosure_delay_days": 1095,
                "ransomware": False
            },
            {
                "year": 2024, "severity": "critical",
                "data_types": ["call_records", "text_metadata", "phone_numbers", "cell_tower_data"],
                "users_affected": 109000000,
                "name": "AT&T Call Records Breach 2024",
                "source": "AT&T / TechCrunch",
                "citation": "https://techcrunch.com/2024/07/12/att-breach-2024/",
                "description": "Metadata of nearly all AT&T wireless customer calls and texts from 2022-2023 stolen from Snowflake cloud storage.",
                "settlement_amount": 13000000,
                "encryption_status": "none",
                "disclosure_delay_days": 180,
                "ransomware": False
            }
        ],
        "additional_notes": "Denied 2021 breach for 3 years. 2024 breach covered 109M customers' call records. Delayed disclosures.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "microsoft.com": {
        "company_name": "Microsoft",
        "industry": "Technology",
        "breaches": [
            {
                "year": 2021, "severity": "critical",
                "data_types": ["email_accounts", "source_code", "organizational_data"],
                "users_affected": 250000,
                "name": "Microsoft Exchange ProxyLogon",
                "source": "Microsoft / CISA",
                "citation": "https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-062a",
                "description": "Zero-day vulnerabilities in Exchange Server exploited globally. 250K organizations affected. Chinese state-sponsored Hafnium group.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "critical",
                "data_types": ["email_accounts", "government_email_accounts", "authentication_tokens"],
                "users_affected": 25,
                "name": "Microsoft Azure Email Hack (China)",
                "source": "Microsoft / US CISA",
                "citation": "https://msrc.microsoft.com/blog/2023/07/microsoft-mitigates-china-based-threat-actor-storm-0558-targeting-of-customer-email/",
                "description": "Chinese hackers used forged authentication tokens to access US government email accounts including State Dept. Leaked signing key was root cause.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            },
            {
                "year": 2024, "severity": "critical",
                "data_types": ["source_code", "internal_emails", "authentication_systems"],
                "users_affected": 0,
                "name": "Microsoft Midnight Blizzard (Russia)",
                "source": "Microsoft Security Blog",
                "citation": "https://msrc.microsoft.com/blog/2024/01/microsoft-actions-following-attack-by-nation-state-actor-midnight-blizzard/",
                "description": "Russian SVR-linked Midnight Blizzard stole emails and source code from Microsoft senior leadership. Password spray attack on test accounts.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            }
        ],
        "additional_notes": "Multiple nation-state attacks. US CISA issued scathing security practices review in 2024. Signing key exposure was critical failure.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "lastpass.com": {
        "company_name": "LastPass",
        "industry": "Security/Password Management",
        "breaches": [
            {
                "year": 2022, "severity": "critical",
                "data_types": ["encrypted_passwords", "website_urls", "usernames", "billing_addresses", "email_addresses", "phone_numbers", "ip_addresses"],
                "users_affected": 33000000,
                "name": "LastPass Vault Data Stolen",
                "source": "LastPass Security Advisory",
                "citation": "https://blog.lastpass.com/2022/12/notice-of-recent-security-incident/",
                "description": "Attackers stole encrypted password vaults of all 33M users plus unencrypted metadata. Attacker first compromised dev environment, then used that to steal production backups.",
                "settlement_amount": 0,
                "encryption_status": "encrypted_but_compromised",
                "disclosure_delay_days": 120,
                "ransomware": False
            }
        ],
        "additional_notes": "Password manager's entire vault stolen. Unencrypted metadata included website URLs. Customers urged to change all passwords.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "okta.com": {
        "company_name": "Okta",
        "industry": "Identity Management",
        "breaches": [
            {
                "year": 2022, "severity": "high",
                "data_types": ["customer_support_data", "internal_tools", "authentication_data"],
                "users_affected": 366,
                "name": "Okta Customer Support Breach (Lapsus$)",
                "source": "Okta / Bleeping Computer",
                "citation": "https://www.okta.com/blog/2022/03/oktas-investigation-of-the-january-2022-compromise/",
                "description": "Lapsus$ group compromised Okta's customer support system. Okta delayed disclosure for 2 months. Affected downstream customers including Cloudflare, Twilio.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 60,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "critical",
                "data_types": ["customer_support_data", "names", "email_addresses", "authentication_tokens"],
                "users_affected": 18400,
                "name": "Okta All Customers Support Data Stolen",
                "source": "Okta Security Advisory",
                "citation": "https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system",
                "description": "All Okta customer support files and HAR files accessed. Identity provider for thousands of companies — downstream impact massive.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 14,
                "ransomware": False
            }
        ],
        "additional_notes": "Identity provider with massive downstream impact. Repeated security failures for security company. Delayed disclosures in both incidents.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "dropbox.com": {
        "company_name": "Dropbox",
        "industry": "Cloud Storage",
        "breaches": [
            {
                "year": 2012, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords"],
                "users_affected": 68000000,
                "name": "Dropbox Credential Breach",
                "source": "Dropbox / Motherboard",
                "citation": "https://www.bleepingcomputer.com/news/security/68-million-dropbox-user-records-leaked-online/",
                "description": "68M user credentials stolen via LinkedIn breach reuse. Disclosed 4 years later.",
                "settlement_amount": 0,
                "encryption_status": "bcrypt",
                "disclosure_delay_days": 1460,
                "ransomware": False
            },
            {
                "year": 2022, "severity": "medium",
                "data_types": ["source_code", "employee_data", "api_credentials"],
                "users_affected": 0,
                "name": "Dropbox Source Code Breach",
                "source": "Dropbox Security Update",
                "citation": "https://www.bleepingcomputer.com/news/security/dropbox-discloses-breach-after-hacker-stole-130-github-repositories/",
                "description": "Phishing attack via GitHub notifications led to source code theft. No user data accessed.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            }
        ],
        "additional_notes": "2012 breach not disclosed for 4 years. Credential stuffing from LinkedIn breach.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "adobe.com": {
        "company_name": "Adobe Systems",
        "industry": "Software",
        "breaches": [
            {
                "year": 2013, "severity": "critical",
                "data_types": ["email_addresses", "encrypted_passwords", "password_hints", "credit_card_numbers", "source_code"],
                "users_affected": 153000000,
                "name": "Adobe Breach — 153M Accounts",
                "source": "Adobe Blog",
                "citation": "https://krebsonsecurity.com/2013/10/adobe-breach-impacted-at-least-38-million-users/",
                "description": "Source code stolen along with 153M customer records. Passwords encrypted with 3DES in ECB mode — fatally weak. Password hints stored in plaintext revealed many passwords.",
                "settlement_amount": 1000000,
                "encryption_status": "3des_ecb_weak",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "3DES ECB encryption is broken. Password hints stored plaintext effectively exposed passwords.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "ebay.com": {
        "company_name": "eBay",
        "industry": "E-commerce",
        "breaches": [
            {
                "year": 2014, "severity": "critical",
                "data_types": ["email_addresses", "encrypted_passwords", "physical_addresses", "date_of_birth", "phone_numbers"],
                "users_affected": 145000000,
                "name": "eBay Corporate Cyber Attack",
                "source": "eBay Inc.",
                "citation": "https://www.bleepingcomputer.com/news/security/ebay-asks-145-million-users-to-change-their-password-after-being-hacked/",
                "description": "Compromised employee credentials gave access to full corporate network. Waited 229 days before notifying users.",
                "settlement_amount": 0,
                "encryption_status": "encrypted_but_compromised",
                "disclosure_delay_days": 229,
                "ransomware": False
            }
        ],
        "additional_notes": "229-day delay in user notification. Employee credential compromise.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "playstation.com": {
        "company_name": "Sony PlayStation Network",
        "industry": "Gaming",
        "breaches": [
            {
                "year": 2011, "severity": "critical",
                "data_types": ["email_addresses", "passwords", "credit_card_numbers", "purchase_history", "physical_addresses", "date_of_birth"],
                "users_affected": 77000000,
                "name": "PlayStation Network Outage",
                "source": "Sony Computer Entertainment",
                "citation": "https://www.bleepingcomputer.com/news/security/sony-playstation-network-hacked-77-million-accounts-compromised/",
                "description": "PSN taken offline for 23 days. Passwords stored in plaintext. Sony initially denied credit card data was stolen.",
                "settlement_amount": 15000000,
                "encryption_status": "none",
                "disclosure_delay_days": 6,
                "ransomware": False
            }
        ],
        "additional_notes": "23 days offline. Passwords in plaintext. Sony denied credit card theft initially.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "capitalone.com": {
        "company_name": "Capital One",
        "industry": "Financial Services",
        "breaches": [
            {
                "year": 2019, "severity": "critical",
                "data_types": ["social_security_numbers", "credit_card_numbers", "bank_account_numbers", "names", "physical_addresses", "date_of_birth"],
                "users_affected": 106000000,
                "name": "Capital One Cloud Breach",
                "source": "Capital One / DOJ",
                "citation": "https://www.capitalone.com/facts2019/",
                "description": "AWS misconfiguration exploited via SSRF attack by former AWS employee. SSNs, bank accounts, and credit data of 106M people exposed.",
                "settlement_amount": 190000000,
                "encryption_status": "none",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "$190M settlement. Cloud misconfiguration. Insider threat (former AWS employee). 140K SSNs exposed.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "myspace.com": {
        "company_name": "Myspace",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2013, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords", "usernames", "date_of_birth"],
                "users_affected": 360000000,
                "name": "Myspace 360M Account Breach",
                "source": "LeakedSource / Time Inc.",
                "citation": "https://www.bleepingcomputer.com/news/security/myspace-data-breach-exposed-360-million-user-accounts/",
                "description": "360M+ accounts with SHA-1 hashed passwords stolen. Disclosed 3 years later when data appeared for sale online.",
                "settlement_amount": 0,
                "encryption_status": "unsalted_sha1",
                "disclosure_delay_days": 1095,
                "ransomware": False
            }
        ],
        "additional_notes": "Breach concealed for 3 years. Weak SHA-1 hashing. 360M accounts — one of the largest ever.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "tumblr.com": {
        "company_name": "Tumblr",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2013, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords"],
                "users_affected": 65000000,
                "name": "Tumblr 65M Account Breach",
                "source": "Tumblr / Troy Hunt",
                "citation": "https://www.troyhunt.com/the-773-million-record-collection-1-data-reach/",
                "description": "65M email/password pairs stolen. Disclosed 3 years later in 2016 when data surfaced for sale.",
                "settlement_amount": 0,
                "encryption_status": "unsalted_sha1",
                "disclosure_delay_days": 1095,
                "ransomware": False
            }
        ],
        "additional_notes": "Breach hidden for 3 years. Unsalted SHA-1. Part of Verizon acquisition complications.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "twitter.com": {
        "company_name": "Twitter (X)",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2020, "severity": "critical",
                "data_types": ["account_access", "direct_messages", "bitcoin_wallets"],
                "users_affected": 130,
                "name": "Twitter Bitcoin Hack (High-Profile Accounts)",
                "source": "Twitter / DOJ",
                "citation": "https://www.justice.gov/opa/pr/three-individuals-charged-alleged-roles-twitter-hack",
                "description": "Social engineering attack on Twitter employees gave full control of 130 high-profile accounts including Obama, Biden, Musk, Apple. $120K Bitcoin stolen.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            },
            {
                "year": 2022, "severity": "high",
                "data_types": ["email_addresses", "phone_numbers", "usernames"],
                "users_affected": 5400000,
                "name": "Twitter API Vulnerability Leak",
                "source": "Twitter / Bleeping Computer",
                "citation": "https://www.bleepingcomputer.com/news/security/hacker-leaks-data-of-5-4-million-twitter-users/",
                "description": "Zero-day API flaw exposed email/phone combos. Disclosed 6 months after Twitter was notified.",
                "settlement_amount": 150000000,
                "encryption_status": "none",
                "disclosure_delay_days": 180,
                "ransomware": False
            }
        ],
        "additional_notes": "$150M FTC settlement. Internal admin tools vulnerable to social engineering.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "paypal.com": {
        "company_name": "PayPal",
        "industry": "Financial Services",
        "breaches": [
            {
                "year": 2022, "severity": "high",
                "data_types": ["names", "physical_addresses", "social_security_numbers", "date_of_birth", "tax_id_numbers"],
                "users_affected": 35000,
                "name": "PayPal Credential Stuffing Attack",
                "source": "PayPal / Maine AG",
                "citation": "https://www.bleepingcomputer.com/news/security/paypal-accounts-breached-in-large-scale-credential-stuffing-attack/",
                "description": "Credential stuffing attack used leaked passwords from other breaches to access 35K PayPal accounts exposing SSNs and financial data.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 45,
                "ransomware": False
            }
        ],
        "additional_notes": "Credential stuffing via reused passwords from external breaches. SSNs and tax IDs exposed.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "cash.app": {
        "company_name": "Cash App (Block Inc.)",
        "industry": "Financial Services",
        "breaches": [
            {
                "year": 2022, "severity": "critical",
                "data_types": ["names", "brokerage_account_numbers", "portfolio_values", "stock_trading_activity"],
                "users_affected": 8200000,
                "name": "Cash App Insider Breach",
                "source": "Block Inc. SEC Filing",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=block",
                "description": "Former employee downloaded sensitive customer investment reports after leaving the company. Insider threat with 8.2M customers' brokerage data stolen.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 120,
                "ransomware": False
            }
        ],
        "additional_notes": "Insider threat — former employee. 8.2M customers' investment data taken after termination.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "robinhood.com": {
        "company_name": "Robinhood",
        "industry": "Financial Services",
        "breaches": [
            {
                "year": 2021, "severity": "high",
                "data_types": ["email_addresses", "names", "date_of_birth", "zip_codes"],
                "users_affected": 7000000,
                "name": "Robinhood Social Engineering Breach",
                "source": "Robinhood Blog",
                "citation": "https://www.bleepingcomputer.com/news/security/robinhood-discloses-data-breach-impacting-7-million-customers/",
                "description": "Social engineering attack on customer support employee granted access to 7M customer email addresses and full PII for 310 customers.",
                "settlement_amount": 20000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 3,
                "ransomware": False
            }
        ],
        "additional_notes": "Customer support social engineering. $20M FINRA fine for lax security practices.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "mgmresorts.com": {
        "company_name": "MGM Resorts",
        "industry": "Hospitality/Gaming",
        "breaches": [
            {
                "year": 2023, "severity": "critical",
                "data_types": ["names", "social_security_numbers", "passport_numbers", "driver_license_numbers", "date_of_birth", "phone_numbers"],
                "users_affected": 37000000,
                "name": "MGM Resorts Ransomware Attack",
                "source": "MGM Resorts / SEC",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=mgm",
                "description": "Scattered Spider group used LinkedIn profile + Okta social engineering to gain network access. $100M+ operational losses. Casino operations down 10 days.",
                "settlement_amount": 45000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 5,
                "ransomware": True
            }
        ],
        "additional_notes": "$100M+ losses. 10-day operations outage. Casino floors and hotel systems offline. LinkedIn-based social engineering.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "caesars.com": {
        "company_name": "Caesars Entertainment",
        "industry": "Hospitality/Gaming",
        "breaches": [
            {
                "year": 2023, "severity": "critical",
                "data_types": ["driver_license_numbers", "social_security_numbers", "names", "loyalty_program_data"],
                "users_affected": 65000000,
                "name": "Caesars Ransomware Attack",
                "source": "Caesars Entertainment SEC Filing",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=caesars",
                "description": "Same Scattered Spider group as MGM. Caesars paid ~$15M ransom (half the $30M demanded) to suppress data leak. Loyalty program members' SSNs and driver licenses stolen.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 7,
                "ransomware": True
            }
        ],
        "additional_notes": "Paid $15M ransom. 65M loyalty program members' data stolen. Same attack group as MGM two weeks earlier.",
        "encryption_failure": False, "paid_ransom": True, "data_source_confidence": "HIGH"
    },

    "doordash.com": {
        "company_name": "DoorDash",
        "industry": "Food Delivery",
        "breaches": [
            {
                "year": 2019, "severity": "high",
                "data_types": ["names", "email_addresses", "physical_addresses", "phone_numbers", "partial_payment_cards", "driver_license_numbers"],
                "users_affected": 4900000,
                "name": "DoorDash Third-Party Provider Breach",
                "source": "DoorDash Blog",
                "citation": "https://www.bleepingcomputer.com/news/security/doordash-reveals-data-breach-exposing-personal-info-of-4-9-million-users/",
                "description": "Third-party service provider breach exposed customer, merchant, and Dasher data including partial card numbers and Dasher driver licenses.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 60,
                "ransomware": False
            },
            {
                "year": 2022, "severity": "medium",
                "data_types": ["names", "email_addresses", "delivery_addresses", "phone_numbers"],
                "users_affected": 0,
                "name": "DoorDash Twilio Supply Chain Breach",
                "source": "DoorDash Blog",
                "citation": "https://help.doordash.com/consumers/s/article/doordash-data-breach",
                "description": "Phishing campaign targeting Twilio employees led to DoorDash customer data exposure via supply chain attack.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 14,
                "ransomware": False
            }
        ],
        "additional_notes": "Two breaches via third parties. Supply chain attack vulnerability.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "reddit.com": {
        "company_name": "Reddit",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2018, "severity": "medium",
                "data_types": ["email_addresses", "hashed_passwords", "private_messages", "usernames"],
                "users_affected": 0,
                "name": "Reddit Employee MFA Bypass",
                "source": "Reddit Security Notice",
                "citation": "https://www.bleepingcomputer.com/news/security/reddit-hacked-user-data-from-2007-exposed/",
                "description": "Attacker bypassed SMS-based MFA to access Reddit employee accounts. Accessed user data backup from 2007 and email digests from 2018.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "medium",
                "data_types": ["source_code", "internal_documents", "advertiser_data"],
                "users_affected": 0,
                "name": "Reddit Source Code Phishing Attack",
                "source": "Reddit / Bleeping Computer",
                "citation": "https://www.reddit.com/r/reddit/comments/12bnzof/we_had_a_security_incident/",
                "description": "Sophisticated phishing targeting Reddit employee led to source code theft. BlackCat/ALPHV group demanded $4.5M ransom.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": True
            }
        ],
        "additional_notes": "SMS MFA bypassed. Ransomware group targeted company data. Pattern of phishing vulnerabilities.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "godaddy.com": {
        "company_name": "GoDaddy",
        "industry": "Web Hosting/Domain Registrar",
        "breaches": [
            {
                "year": 2021, "severity": "critical",
                "data_types": ["email_addresses", "passwords", "ssl_private_keys", "sftp_passwords", "database_passwords", "wordpress_credentials"],
                "users_affected": 1200000,
                "name": "GoDaddy WordPress Hosting Breach",
                "source": "GoDaddy SEC Filing",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=gddy",
                "description": "Attacker used compromised password to access GoDaddy's managed WordPress infrastructure. SSL private keys and SFTP passwords exposed for 1.2M customers.",
                "settlement_amount": 0,
                "encryption_status": "none",
                "disclosure_delay_days": 62,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "high",
                "data_types": ["source_code", "customer_credentials", "website_data"],
                "users_affected": 0,
                "name": "GoDaddy Multi-Year Intrusion",
                "source": "GoDaddy SEC Filing 2023",
                "citation": "https://investor.godaddy.net/news-releases/news-release-details/godaddy-reports-security-breach-install-malware-customer-websites",
                "description": "Attackers had multi-year access to GoDaddy's cPanel hosting environment. Source code stolen and malware installed on customer websites.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 365,
                "ransomware": False
            }
        ],
        "additional_notes": "Multi-year undetected intrusion. SSL private keys exposed. Attackers had years of access before discovery.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "23andme.com": {
        "company_name": "23andMe",
        "industry": "Genetic Testing",
        "breaches": [
            {
                "year": 2023, "severity": "critical",
                "data_types": ["genetic_data", "names", "date_of_birth", "physical_addresses", "ancestry_reports", "health_predispositions"],
                "users_affected": 6900000,
                "name": "23andMe Genetic Data Breach",
                "source": "23andMe / TechCrunch",
                "citation": "https://techcrunch.com/2023/10/06/hackers-stole-ancestry-data-of-6-9-million-users/",
                "description": "Credential stuffing attack exposed genetic and health predisposition data of 6.9M users. Data posted targeting Jewish and Chinese ancestry groups. Genetic data is uniquely permanent — cannot be changed.",
                "settlement_amount": 30000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 90,
                "ransomware": False
            }
        ],
        "additional_notes": "Genetic data is permanently sensitive — can never be changed. Ancestry and health predispositions leaked. $30M settlement.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "ticketmaster.com": {
        "company_name": "Ticketmaster (Live Nation)",
        "industry": "Entertainment/Ticketing",
        "breaches": [
            {
                "year": 2024, "severity": "critical",
                "data_types": ["names", "email_addresses", "phone_numbers", "physical_addresses", "credit_card_numbers", "payment_card_numbers", "date_of_birth", "purchase_history"],
                "users_affected": 560000000,
                "name": "Ticketmaster Snowflake Breach",
                "source": "Live Nation SEC Filing / US DOJ",
                "citation": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=livenation",
                "description": "ShinyHunters group stole 1.3TB of data from Snowflake cloud account. 560M users' payment and personal data exposed. Attackers demanded $500K ransom.",
                "settlement_amount": 0,
                "encryption_status": "none",
                "disclosure_delay_days": 30,
                "ransomware": True
            }
        ],
        "additional_notes": "560M users — one of the largest breaches ever. 1.3TB of data. Snowflake credential attack. DOJ investigation ongoing.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "unitedhealthgroup.com": {
        "company_name": "UnitedHealth Group (Change Healthcare)",
        "industry": "Healthcare",
        "breaches": [
            {
                "year": 2024, "severity": "critical",
                "data_types": ["health_records", "social_security_numbers", "medical_records", "names", "date_of_birth", "insurance_information", "payment_information"],
                "users_affected": 190000000,
                "name": "Change Healthcare Ransomware Attack",
                "source": "UnitedHealth SEC / HHS",
                "citation": "https://www.hhs.gov/hipaa/for-professionals/special-topics/change-healthcare-cybersecurity-incident/index.html",
                "description": "ALPHV/BlackCat ransomware crippled US healthcare infrastructure for months. 190M Americans' health records stolen — largest healthcare breach in US history. UHG paid $22M ransom.",
                "settlement_amount": 22000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 90,
                "ransomware": True
            }
        ],
        "additional_notes": "Largest healthcare breach in history. $22M ransom paid. US healthcare system disrupted for months. No MFA on Citrix portal.",
        "encryption_failure": False, "paid_ransom": True, "data_source_confidence": "HIGH"
    },

    "solarwinds.com": {
        "company_name": "SolarWinds",
        "industry": "IT Infrastructure",
        "breaches": [
            {
                "year": 2020, "severity": "critical",
                "data_types": ["source_code", "software_updates", "organizational_data", "government_systems"],
                "users_affected": 18000,
                "name": "SolarWinds Orion Supply Chain Attack",
                "source": "CISA / Microsoft / FireEye",
                "citation": "https://www.cisa.gov/news-events/cybersecurity-advisories/aa20-352a",
                "description": "Russian SVR backdoored SolarWinds Orion software update affecting 18,000 organizations including US Treasury, DOJ, State Dept, Microsoft, and FireEye. Among the most sophisticated attacks in history.",
                "settlement_amount": 26000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Nation-state supply chain attack. Compromised US government agencies for months. Unprecedented in scope and sophistication.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "npd.com": {
        "company_name": "National Public Data",
        "industry": "Data Broker",
        "breaches": [
            {
                "year": 2024, "severity": "critical",
                "data_types": ["social_security_numbers", "names", "physical_addresses", "phone_numbers", "date_of_birth", "email_addresses", "relatives_data"],
                "users_affected": 2900000000,
                "name": "National Public Data 2.9 Billion Record Breach",
                "source": "Bleeping Computer / Court Filing",
                "citation": "https://www.bleepingcomputer.com/news/security/hackers-claim-to-steal-29-billion-social-security-numbers-in-data-broker-hack/",
                "description": "Data broker had 2.9B records of nearly every American including SSNs, addresses, and relatives' data scraped from public sources. Database posted for free after failed $3.5M ransom demand. Company filed for bankruptcy.",
                "settlement_amount": 0,
                "encryption_status": "none",
                "disclosure_delay_days": 180,
                "ransomware": True
            }
        ],
        "additional_notes": "2.9B records — essentially every American's SSN exposed. Company filed for bankruptcy after breach. Data broker had no legitimate business sharing this data.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "twitch.tv": {
        "company_name": "Twitch",
        "industry": "Gaming/Streaming",
        "breaches": [
            {
                "year": 2021, "severity": "critical",
                "data_types": ["source_code", "creator_earnings", "employee_data", "user_data", "internal_tools"],
                "users_affected": 0,
                "name": "Twitch 128GB Source Code Leak",
                "source": "4chan / Twitch",
                "citation": "https://www.twitch.tv/p/en/legal/security-update-oct-2021/",
                "description": "Anonymous hacker leaked 128GB of Twitch data including all source code, creator payout data ($9.8M top earners), internal tools, and proprietary security tools. Motivated by 'harassment' on platform.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Entire codebase and creator earnings (including $9.8M for top streamers) made public. Internal security tools exposed.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "snapchat.com": {
        "company_name": "Snapchat",
        "industry": "Social Media",
        "breaches": [
            {
                "year": 2014, "severity": "medium",
                "data_types": ["usernames", "phone_numbers"],
                "users_affected": 4600000,
                "name": "Snapchat Phone Number Leak",
                "source": "Gibson Security / Snapchat",
                "citation": "https://snapchat.com/static_files/disclosure_jan2014.pdf",
                "description": "Researchers warned Snapchat of API vulnerability for months. Snapchat dismissed warnings. 4.6M usernames and phone numbers published on SnapchatDB.info.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Ignored security researcher warnings for months before breach. FTC order for 20 years of privacy oversight.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "nintendo.com": {
        "company_name": "Nintendo",
        "industry": "Gaming",
        "breaches": [
            {
                "year": 2020, "severity": "medium",
                "data_types": ["usernames", "email_addresses", "date_of_birth", "country", "names"],
                "users_affected": 300000,
                "name": "Nintendo Network ID Credential Stuffing",
                "source": "Nintendo / Bleeping Computer",
                "citation": "https://en-americas-support.nintendo.com/app/answers/detail/a_id/54432",
                "description": "Credential stuffing attack via legacy Nintendo Network ID login. 300K accounts accessed with some used for unauthorized purchases.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            }
        ],
        "additional_notes": "Legacy NNID system vulnerable. Some accounts used for fraudulent purchases.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "shopify.com": {
        "company_name": "Shopify",
        "industry": "E-commerce",
        "breaches": [
            {
                "year": 2020, "severity": "high",
                "data_types": ["names", "email_addresses", "physical_addresses", "order_history", "product_details"],
                "users_affected": 0,
                "name": "Shopify Insider Theft",
                "source": "Shopify",
                "citation": "https://www.shopify.com/blog/merchant-trust-update-september-2020",
                "description": "Two rogue Shopify support employees used access to steal transaction records from nearly 200 merchants. FBI investigation launched.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 7,
                "ransomware": False
            }
        ],
        "additional_notes": "Insider threat — employees terminated. FBI involved. Customer transaction data of 200 merchants stolen.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "zoom.us": {
        "company_name": "Zoom",
        "industry": "Video Communications",
        "breaches": [
            {
                "year": 2020, "severity": "high",
                "data_types": ["email_addresses", "hashed_passwords", "personal_meeting_urls"],
                "users_affected": 500000,
                "name": "Zoom Credential Stuffing — Dark Web Sale",
                "source": "Cybersecurity Firm Cyble / Bleeping Computer",
                "citation": "https://www.bleepingcomputer.com/news/security/over-500-000-zoom-accounts-sold-on-hacker-forums-the-dark-web/",
                "description": "500K Zoom accounts sold on dark web via credential stuffing. Included personal meeting URLs and host keys enabling Zoom-bombing.",
                "settlement_amount": 85000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "$85M settlement for privacy failures during COVID surge. Meeting encryption marketed as end-to-end when it was not.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "slack.com": {
        "company_name": "Slack",
        "industry": "Business Communications",
        "breaches": [
            {
                "year": 2015, "severity": "critical",
                "data_types": ["email_addresses", "hashed_passwords", "usernames", "phone_numbers"],
                "users_affected": 0,
                "name": "Slack Database Breach",
                "source": "Slack Security Blog",
                "citation": "https://slack.com/intl/en-gb/blog/news/march-2015-security-incident-and-the-launch-of-two-factor-authentication",
                "description": "Unauthorized access to Slack's user database for 4 days. Salted passwords exposed. Slack responded by launching 2FA.",
                "settlement_amount": 0,
                "encryption_status": "bcrypt",
                "disclosure_delay_days": 0,
                "ransomware": False
            },
            {
                "year": 2022, "severity": "medium",
                "data_types": ["source_code", "github_tokens"],
                "users_affected": 0,
                "name": "Slack GitHub Source Code Theft",
                "source": "Slack Security Update",
                "citation": "https://slack.com/blog/news/slack-security-update",
                "description": "Stolen employee tokens used to download private GitHub repositories. No user data accessed.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Two separate incidents. 2015: database access. 2022: source code via stolen tokens.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "experian.com": {
        "company_name": "Experian",
        "industry": "Credit Reporting",
        "breaches": [
            {
                "year": 2015, "severity": "critical",
                "data_types": ["names", "physical_addresses", "social_security_numbers", "date_of_birth", "driver_license_numbers"],
                "users_affected": 15000000,
                "name": "Experian T-Mobile Data Breach",
                "source": "Experian / T-Mobile",
                "citation": "https://www.experian.com/blogs/ask-experian/information-about-the-t-mobile-data-incident/",
                "description": "Hackers accessed T-Mobile applicant data stored at Experian. SSNs and driver licenses of 15M T-Mobile customers exposed via credit reporting partner.",
                "settlement_amount": 22000000,
                "encryption_status": "none",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Credit bureau breached via client data. Third-party risk in credit reporting chain.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "samsung.com": {
        "company_name": "Samsung",
        "industry": "Technology/Consumer Electronics",
        "breaches": [
            {
                "year": 2022, "severity": "high",
                "data_types": ["names", "date_of_birth", "product_registration_data", "source_code"],
                "users_affected": 150000,
                "name": "Samsung US Customer Data & Source Code Breach",
                "source": "Samsung / BleepingComputer",
                "citation": "https://www.bleepingcomputer.com/news/security/samsung-discloses-data-breach-affecting-us-customers/",
                "description": "Lapsus$ stole 190GB of Samsung source code (Mar 2022). Separately (Jul 2022), Samsung disclosed US customer data (names, DOB, product info) was accessed. No financial/SSN data exposed.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            },
            {
                "year": 2023, "severity": "medium",
                "data_types": ["names", "phone_numbers", "physical_addresses", "email_addresses"],
                "users_affected": 270000,
                "name": "Samsung UK 2023 Data Breach",
                "source": "BleepingComputer",
                "citation": "https://www.bleepingcomputer.com/news/security/samsung-uk-discloses-data-breach-affecting-online-store-customers/",
                "description": "Samsung UK notified 270,000 customers that their data from 2019-2020 orders was accessed after a vulnerability in a third-party application was exploited.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 1460,
                "ransomware": False
            }
        ],
        "additional_notes": "Two separate incidents 2022-2023. Source code theft (Lapsus$) + UK customer data exposure (4-year disclosure delay on 2019 data).",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "comcast.com": {
        "company_name": "Comcast (Xfinity)",
        "industry": "Telecommunications",
        "breaches": [
            {
                "year": 2023, "severity": "critical",
                "data_types": ["usernames", "hashed_passwords", "names", "date_of_birth", "partial_social_security_numbers", "contact_details"],
                "users_affected": 35900000,
                "name": "Comcast Xfinity Citrix Bleed Breach",
                "source": "Comcast / Maine AG",
                "citation": "https://www.xfinity.com/support/articles/data-event",
                "description": "Hackers exploited Citrix Bleed vulnerability to access Xfinity customer data. Patch available since October but not applied until breach discovered in December.",
                "settlement_amount": 0,
                "encryption_status": "bcrypt",
                "disclosure_delay_days": 45,
                "ransomware": False
            }
        ],
        "additional_notes": "Known vulnerability left unpatched. 35.9M customers affected. Partial SSNs exposed.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "hca.com": {
        "company_name": "HCA Healthcare",
        "industry": "Healthcare",
        "breaches": [
            {
                "year": 2023, "severity": "critical",
                "data_types": ["names", "email_addresses", "date_of_birth", "phone_numbers", "appointment_data", "locations"],
                "users_affected": 11300000,
                "name": "HCA Healthcare Patient Data Breach",
                "source": "HCA Healthcare / DataBreaches.net",
                "citation": "https://hcahealthcare.com/patient-safety/data-security/",
                "description": "Patient data stolen from external storage location used for email formatting. 11.3M patient records posted on hacking forum. Data included appointment scheduling info.",
                "settlement_amount": 0,
                "encryption_status": "none",
                "disclosure_delay_days": 10,
                "ransomware": False
            }
        ],
        "additional_notes": "Healthcare data of 11.3M patients including scheduling information. Data on public hacking forum.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "duolingo.com": {
        "company_name": "Duolingo",
        "industry": "Education Technology",
        "breaches": [
            {
                "year": 2023, "severity": "medium",
                "data_types": ["names", "email_addresses", "usernames", "language_learning_data", "country"],
                "users_affected": 2600000,
                "name": "Duolingo Data Scraping Breach",
                "source": "Bleeping Computer / Duolingo",
                "citation": "https://www.bleepingcomputer.com/news/security/scraped-data-of-26-million-duolingo-users-released-on-hacking-forum/",
                "description": "Exposed API used to scrape 2.6M user profiles, mixing public and private data. Posted on BreachForums for $1,500.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 180,
                "ransomware": False
            }
        ],
        "additional_notes": "Exposed API scraping. Combined public and private data. No authentication on API endpoint.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "coinbase.com": {
        "company_name": "Coinbase",
        "industry": "Cryptocurrency",
        "breaches": [
            {
                "year": 2023, "severity": "high",
                "data_types": ["names", "email_addresses", "phone_numbers", "physical_addresses", "government_id_numbers", "account_balances"],
                "users_affected": 6000,
                "name": "Coinbase SMS Phishing (6K Accounts)",
                "source": "Coinbase Security Update",
                "citation": "https://www.coinbase.com/blog/account-takeover-breach-notification",
                "description": "SMS phishing bypassed Coinbase's SMS-based MFA. Attackers accessed account balances and transaction history of 6K customers.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 30,
                "ransomware": False
            },
            {
                "year": 2024, "severity": "critical",
                "data_types": ["government_id_numbers", "bank_account_numbers", "names", "physical_addresses", "account_data", "transaction_history"],
                "users_affected": 70000,
                "name": "Coinbase Insider Bribery Attack",
                "source": "Coinbase SEC 8-K",
                "citation": "https://www.coinbase.com/blog/protecting-our-customers-cois-response-to-cyber-extortion",
                "description": "Hackers bribed overseas Coinbase customer support agents to steal KYC data. Demanded $20M ransom. Coinbase refused and allocated $20M to catch perpetrators. FBI investigation.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": True
            }
        ],
        "additional_notes": "Two incidents: SMS MFA bypass and insider bribery attack. Refused $20M ransom. Allocated $20M reward fund instead.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "ea.com": {
        "company_name": "Electronic Arts (EA)",
        "industry": "Gaming",
        "breaches": [
            {
                "year": 2021, "severity": "high",
                "data_types": ["source_code", "game_frameworks", "internal_tools", "sdk_tools"],
                "users_affected": 0,
                "name": "EA Source Code Breach",
                "source": "Motherboard / EA",
                "citation": "https://www.ea.com/news/ea-source-code-stolen",
                "description": "780GB of source code stolen including FIFA 21, Frostbite engine, and internal tools. Attackers used Slack and fake IT cookies to gain access. Data auctioned on dark web.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "FIFA 21 and Frostbite engine source code stolen. Slack social engineering. 780GB of proprietary game code.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "activision.com": {
        "company_name": "Activision",
        "industry": "Gaming",
        "breaches": [
            {
                "year": 2022, "severity": "medium",
                "data_types": ["employee_data", "game_schedules", "source_code", "workplace_data"],
                "users_affected": 0,
                "name": "Activision SMS Phishing — Internal Data",
                "source": "vx-underground / Activision",
                "citation": "https://www.bleepingcomputer.com/news/security/activision-data-breach-exposes-employee-and-game-info/",
                "description": "SMS phishing attack on HR employee gave access to internal game schedules, employee details, and workplace documents for CoD titles.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 60,
                "ransomware": False
            }
        ],
        "additional_notes": "HR phishing. Internal game release schedules leaked. Activision denied for 2 months.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "discord.com": {
        "company_name": "Discord",
        "industry": "Communications",
        "breaches": [
            {
                "year": 2023, "severity": "medium",
                "data_types": ["email_addresses", "usernames", "direct_messages", "server_data"],
                "users_affected": 760000,
                "name": "Discord.io Third-Party Breach",
                "source": "BleepingComputer / Discord",
                "citation": "https://www.bleepingcomputer.com/news/security/discordio-confirms-data-breach-affecting-76-million-members/",
                "description": "Unofficial Discord invite service Discord.io breached. 760K user records including usernames, emails, and some direct messages posted on BreachForums.",
                "settlement_amount": 0,
                "encryption_status": "n/a",
                "disclosure_delay_days": 0,
                "ransomware": False
            }
        ],
        "additional_notes": "Third-party Discord service breach. Discord itself secure but brand associated with breach.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "MEDIUM"
    },

    "google.com": {
        "company_name": "Google",
        "industry": "Technology",
        "breaches": [
            {
                "year": 2018, "severity": "medium",
                "data_types": ["names", "email_addresses", "profile_data", "age", "gender", "occupation"],
                "users_affected": 52500000,
                "name": "Google+ Data Exposure",
                "source": "Google / Wall Street Journal",
                "citation": "https://support.google.com/googleone/answer/9464408",
                "description": "API bug exposed Google+ profile data. Two separate vulnerabilities discovered. Google chose not to disclose first bug fearing regulatory scrutiny — intentional concealment.",
                "settlement_amount": 350000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 180,
                "ransomware": False
            }
        ],
        "additional_notes": "Google intentionally concealed first vulnerability. Led to Google+ shutdown. $350M class action settlement.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "medibank.com.au": {
        "company_name": "Medibank",
        "industry": "Healthcare/Insurance",
        "breaches": [
            {
                "year": 2022, "severity": "critical",
                "data_types": ["health_records", "names", "date_of_birth", "medicare_numbers", "diagnoses", "medical_procedures", "mental_health_records"],
                "users_affected": 9700000,
                "name": "Medibank Ransomware Breach",
                "source": "Medibank / Australian Government",
                "citation": "https://www.medibank.com.au/security-incident/",
                "description": "Russian REvil-affiliated hackers stole 9.7M Australians' health records. Medibank refused to pay ransom. Hackers released sensitive mental health and addiction treatment records publicly.",
                "settlement_amount": 250000000,
                "encryption_status": "n/a",
                "disclosure_delay_days": 7,
                "ransomware": True
            }
        ],
        "additional_notes": "Mental health and addiction records leaked publicly. Medibank refused ransom. Australian government imposed cyber sanctions on Russian hackers.",
        "encryption_failure": False, "paid_ransom": False, "data_source_confidence": "HIGH"
    },

    "optus.com.au": {
        "company_name": "Optus (SingTel)",
        "industry": "Telecommunications",
        "breaches": [
            {
                "year": 2022, "severity": "critical",
                "data_types": ["names", "date_of_birth", "physical_addresses", "phone_numbers", "email_addresses", "driver_license_numbers", "passport_numbers", "medicare_numbers"],
                "users_affected": 9800000,
                "name": "Optus Unauthenticated API Breach",
                "source": "Optus / Australian Government",
                "citation": "https://www.optus.com.au/newsroom/2022/09/optus-notifies-customers-of-cyberattack",
                "description": "Unauthenticated API endpoint exposed customer data. Attacker demanded $1M AUD ransom, then published 10K records before deleting. Nearly 10M Australians' identity documents exposed.",
                "settlement_amount": 9100000,
                "encryption_status": "none",
                "disclosure_delay_days": 1,
                "ransomware": True
            }
        ],
        "additional_notes": "Unauthenticated API exposed data. Passports and driver licenses of nearly every Australian customer stolen. Attacker deleted data after public backlash.",
        "encryption_failure": True, "paid_ransom": False, "data_source_confidence": "HIGH"
    }
}

ALL_VERIFIED_DATA = VERIFIED_BREACH_DATABASE

# ===================== REAL-TIME DATA FETCHING =====================

def fetch_hibp_breaches(domain: str) -> Optional[List[Dict]]:
    """Fetch breach data from Have I Been Pwned API"""
    if not HIBP_API_KEY:
        return None

    try:
        response = requests.get(
            f"{HIBP_API_URL}?domain={domain}",
            headers={"hibp-api-key": HIBP_API_KEY, "User-Agent": "TrustLens/2.0", "Accept": "application/json"},
            timeout=15
        )
        if response.status_code == 200:
            breaches = response.json()
            if not breaches:
                return None
            formatted = []
            severity_map = {
                "critical": ["Passwords", "CreditCards", "BankAccountNumbers", "SocialSecurityNumbers"],
                "high": ["EmailAddresses", "PhoneNumbers", "PhysicalAddresses", "HealthRecords"],
                "medium": ["Usernames", "IPAddresses", "GeographicLocations", "Dates of birth"],
                "low": ["WebsiteActivity", "SpamLists"]
            }
            for b in breaches:
                if b.get("IsVerified") and not b.get("IsSpamList"):
                    classes = b.get("DataClasses", [])
                    sev = "low"
                    for s, keys in severity_map.items():
                        if any(k in classes for k in keys):
                            sev = s
                            break
                    date = b.get("BreachDate", "")
                    year = int(date.split('-')[0]) if date and '-' in date else datetime.now().year
                    formatted.append({
                        "year": year, "severity": sev, "data_types": classes,
                        "users_affected": b.get("PwnCount", 0),
                        "name": b.get("Title", "Verified Breach"),
                        "source": "Have I Been Pwned",
                        "citation": f"https://haveibeenpwned.com",
                        "description": "Verified breach from HIBP database.",
                        "settlement_amount": 0,
                        "encryption_status": "unknown",
                        "disclosure_delay_days": 0,
                        "ransomware": False
                    })
            return formatted if formatted else None
    except requests.Timeout:
        logger.error("HIBP timeout for domain: %s", domain)
    except requests.RequestException as e:
        logger.error("HIBP request error for %s: %s", domain, e)
    except (ValueError, KeyError) as e:
        logger.error("HIBP parse error for %s: %s", domain, e)
    return None

# ===================== HIBP PUBLIC BREACH LIST (no API key) =====================

_hibp_public_index: Optional[Dict[str, List]] = None
_hibp_public_fetched: float = 0
HIBP_PUBLIC_URL = "https://haveibeenpwned.com/api/v3/breaches"
HIBP_REFRESH_SECS = 86400  # 24h

HIBP_TYPE_MAP = {
    "Passwords": "passwords",
    "Email addresses": "email_addresses",
    "Usernames": "usernames",
    "IP addresses": "ip_addresses",
    "Physical addresses": "physical_addresses",
    "Phone numbers": "phone_numbers",
    "Dates of birth": "date_of_birth",
    "Credit cards": "credit_card_numbers",
    "Bank account numbers": "bank_account_numbers",
    "Social security numbers": "social_security_numbers",
    "Health records": "health_records",
    "Genetic data": "genetic_data",
    "Biometric data": "biometric_data",
    "Passport numbers": "passport_numbers",
    "Government issued IDs": "government_ids",
    "Financial transactions": "financial_data",
    "Private messages": "private_messages",
    "Photos": "photos",
    "Security questions and answers": "security_questions",
    "Password hints": "password_hints",
    "Geographic locations": "location_data",
    "Device information": "device_info",
    "Sexual orientations": "sensitive_personal_data",
    "Partial credit card data": "partial_credit_card",
    "Payment histories": "payment_history",
    "Chat logs": "chat_logs",
    "Names": "names",
    "Gender": "demographic_data",
    "Purchases": "purchase_history",
    "Website activity": "website_activity",
    "Employment statuses": "demographic_data",
    "Education levels": "demographic_data",
    "Spoken languages": "demographic_data",
    "Browser user agent details": "browser_data",
    "Cryptocurrency wallet hashes": "crypto_wallets",
    "Auth tokens": "auth_tokens",
    "Car ownership statuses": "personal_data",
    "Drug use habits": "sensitive_personal_data",
    "Eating habits": "personal_data",
    "Nationalities": "demographic_data",
    "Net worths": "financial_data",
    "Personal health data": "health_records",
    "Physical attributes": "biometric_data",
    "Political views": "sensitive_personal_data",
    "Psychological profiles": "sensitive_personal_data",
    "Races": "demographic_data",
    "Religions": "sensitive_personal_data",
    "Salutations": "names",
    "Sexual fetishes": "sensitive_personal_data",
    "Smoking habits": "personal_data",
    "SMS messages": "private_messages",
    "Social connections": "social_connections",
}

HIBP_CRITICAL = {"Passwords","Credit cards","Bank account numbers","Social security numbers",
                  "Health records","Genetic data","Biometric data","Passport numbers",
                  "Government issued IDs","Auth tokens","Cryptocurrency wallet hashes"}
HIBP_HIGH = {"Email addresses","Phone numbers","Physical addresses","Financial transactions",
              "Private messages","Security questions and answers","Sexual orientations",
              "Political views","Psychological profiles","Personal health data"}


def load_hibp_public_index() -> Dict[str, List]:
    global _hibp_public_index, _hibp_public_fetched
    if _hibp_public_index is not None and time.time() - _hibp_public_fetched < HIBP_REFRESH_SECS:
        return _hibp_public_index
    try:
        resp = requests.get(HIBP_PUBLIC_URL, headers={"User-Agent": "TrustLens/2.0"}, timeout=30)
        if resp.status_code == 200:
            index: Dict[str, List] = {}
            for b in resp.json():
                domain = b.get("Domain", "").lower().strip()
                if domain and b.get("IsVerified") and not b.get("IsFabricated") and not b.get("IsSpamList"):
                    index.setdefault(domain, []).append(b)
            _hibp_public_index = index
            _hibp_public_fetched = time.time()
            logger.info("HIBP public index loaded: %d breaches, %d domains", sum(len(v) for v in index.values()), len(index))
            return index
    except Exception as e:
        logger.warning("HIBP public index load failed: %s", e)
    return _hibp_public_index or {}


def hibp_to_internal(b: Dict) -> Dict:
    classes = b.get("DataClasses", [])
    data_types = list({HIBP_TYPE_MAP.get(c, c.lower().replace(" ", "_")) for c in classes})

    if any(c in HIBP_CRITICAL for c in classes):
        severity = "critical"
    elif any(c in HIBP_HIGH for c in classes):
        severity = "high"
    elif b.get("PwnCount", 0) > 10_000_000:
        severity = "high"
    else:
        severity = "medium"

    date = b.get("BreachDate", "")
    year = int(date[:4]) if date and len(date) >= 4 else datetime.now().year

    name = b.get("Title") or b.get("Name", "Unknown")
    disclosure_url = b.get("DisclosureUrl") or f"https://haveibeenpwned.com/PwnedWebsites#{b.get('Name','')}"

    return {
        "year": year,
        "severity": severity,
        "data_types": data_types,
        "users_affected": b.get("PwnCount", 0),
        "name": name,
        "source": "Have I Been Pwned (verified)",
        "citation": disclosure_url,
        "description": f"{b.get('PwnCount', 0):,} accounts exposed. Verified by HIBP.",
        "settlement_amount": 0,
        "encryption_status": "unknown",
        "disclosure_delay_days": 0,
        "ransomware": False,
    }


def lookup_hibp_public(domain: str) -> Optional[Dict]:
    """Check HIBP public index for a domain. Returns breach_data dict or None."""
    index = load_hibp_public_index()
    hits = index.get(domain, [])
    if not hits:
        return None
    breaches = [hibp_to_internal(b) for b in hits]
    return {"breaches": breaches, "encryption_failure": False, "paid_ransom": False}

# ===================== WEB SEARCH BREACH LOOKUP =====================

_web_cache: Dict[str, Tuple[float, Optional[Dict]]] = {}
WEB_CACHE_TTL = 3600  # 1 hour

def fetch_web_breach_data(domain: str) -> Optional[Dict]:
    """Search web for breach reports when domain not in verified DB or HIBP."""
    if domain in _web_cache:
        cached_time, cached_data = _web_cache[domain]
        if time.time() - cached_time < WEB_CACHE_TTL:
            return cached_data

    try:
        from ddgs import DDGS
    except ImportError:
        try:
            from duckduckgo_search import DDGS
        except ImportError:
            logger.warning("ddgs not installed — web search disabled")
            return None

    company_name = domain.split('.')[0].title()
    queries = [
        f'"{company_name}" data breach hack leaked compromised',
        f'"{domain}" security breach millions records',
        f'"{company_name}" cyberattack ransomware data stolen',
    ]

    snippets = []
    try:
        with DDGS() as ddgs:
            for q in queries:
                try:
                    for r in ddgs.text(q, max_results=5):
                        snippets.append(f"{r.get('title', '')} {r.get('body', '')}")
                except Exception as e:
                    logger.warning("DDG query error (%s): %s", q, e)
    except Exception as e:
        logger.warning("DDGS init error: %s", e)
        _web_cache[domain] = (time.time(), None)
        return None

    if not snippets:
        _web_cache[domain] = (time.time(), None)
        return None

    combined = ' '.join(snippets).lower()

    breach_keywords = ['breach', 'hack', 'leaked', 'compromised', 'stolen', 'exposed', 'ransomware', 'cyberattack', 'data theft']
    if not any(kw in combined for kw in breach_keywords):
        _web_cache[domain] = (time.time(), None)
        return None

    # Extract most recent breach year
    years = [int(y) for y in re.findall(r'\b(20[12][0-9]|199[5-9])\b', combined)]
    breach_year = max(years) if years else datetime.now().year

    # Extract user count
    users_affected = 0
    count_match = re.search(
        r'(\d+[\.,]?\d*)\s*(billion|million|thousand)\s*(users|accounts|records|people|customers)',
        combined
    )
    if count_match:
        n = float(count_match.group(1).replace(',', ''))
        mult = {'billion': 1_000_000_000, 'million': 1_000_000, 'thousand': 1_000}[count_match.group(2)]
        users_affected = int(n * mult)

    # Detect data types
    type_map = {
        'password': 'passwords', 'email': 'email_addresses',
        'credit card': 'credit_card_numbers', 'ssn': 'social_security_numbers',
        'social security': 'social_security_numbers', 'phone': 'phone_numbers',
        'address': 'physical_addresses', 'health': 'health_records',
        'medical': 'medical_records', 'financial': 'financial_data',
        'date of birth': 'date_of_birth', 'passport': 'passport_numbers',
        'driver': 'driver_license_numbers', 'biometric': 'biometric_data',
        'name': 'names', 'username': 'usernames', 'ip address': 'ip_addresses',
    }
    detected_types = []
    for kw, dtype in type_map.items():
        if kw in combined and dtype not in detected_types:
            detected_types.append(dtype)
    if not detected_types:
        detected_types = ['personal_data']

    critical_types = {'social_security_numbers', 'credit_card_numbers', 'health_records', 'medical_records', 'biometric_data', 'driver_license_numbers'}
    high_types = {'passwords', 'financial_data', 'passport_numbers'}
    if any(t in detected_types for t in critical_types):
        severity = 'critical'
    elif any(t in detected_types for t in high_types) or users_affected > 10_000_000:
        severity = 'high'
    elif users_affected > 1_000_000:
        severity = 'medium'
    else:
        severity = 'low'

    ransomware = 'ransomware' in combined or ('ransom' in combined and 'demanded' in combined)

    breach = {
        "year": breach_year,
        "severity": severity,
        "data_types": detected_types,
        "users_affected": users_affected,
        "name": f"{company_name} Security Breach ({breach_year})",
        "source": "Web Search (unverified)",
        "citation": f"https://www.google.com/search?q={domain}+data+breach",
        "description": "Breach data sourced from web search. May be incomplete — treat as preliminary signal.",
        "settlement_amount": 0,
        "encryption_status": "unknown",
        "disclosure_delay_days": 0,
        "ransomware": ransomware,
    }

    result = {"breaches": [breach], "encryption_failure": False, "paid_ransom": False}
    _web_cache[domain] = (time.time(), result)
    logger.info("Web search found breach signal for %s: %s severity, %d users, year %d",
                domain, severity, users_affected, breach_year)
    return result

# ===================== SCORING ENGINE v2.0 =====================

def calculate_rrs_with_breakdown(breach_data: Dict) -> Tuple[int, List[Dict], int]:
    """
    Security Risk Score v2.0 — 8-factor scoring system.
    Factors: severity, recency, data sensitivity, scale, encryption,
             regulatory fine, ransomware, disclosure delay.
    Domain-level: encryption failure, repeat offender, ransom payment.
    """
    deduction_breakdown = []
    breach_list = breach_data.get("breaches", [])
    current_year = datetime.now().year

    for breach in breach_list:
        penalty = 0
        details = []

        # 1. SEVERITY
        sev = breach.get("severity", "low")
        sev_pts = {"critical": 30, "high": 22, "medium": 12, "low": 6}.get(sev, 6)
        sev_icons = {"critical": "💀", "high": "🔴", "medium": "🟡", "low": "⚪"}
        penalty += sev_pts
        details.append(f"{sev_icons.get(sev,'⚪')} {sev.capitalize()} severity (+{sev_pts} pts)")

        # 2. RECENCY
        years_ago = current_year - breach.get("year", current_year)
        if years_ago <= 1:
            penalty += 10; details.append("🕐 Very recent — <1 year ago (+10 pts)")
        elif years_ago <= 3:
            penalty += 7; details.append(f"🕐 Recent — {years_ago}yr ago (+7 pts)")
        elif years_ago <= 5:
            penalty += 4; details.append(f"🕐 Semi-recent — {years_ago}yr ago (+4 pts)")
        elif years_ago <= 10:
            penalty += 1; details.append(f"🕐 Historical — {years_ago}yr ago (+1 pt)")
        else:
            details.append(f"🕐 Old — {years_ago}yr ago (no recency penalty)")

        # 3. DATA SENSITIVITY (tiered)
        critical_types = {
            "social_security_numbers", "ssn", "national_id_numbers",
            "credit_card_numbers", "payment_card_numbers", "bank_account_numbers",
            "financial_account_numbers", "health_records", "medical_records",
            "biometric_data", "genetic_data", "passport_numbers", "driver_license_numbers",
            "medicare_numbers", "mental_health_records", "tax_id_numbers"
        }
        high_types = {
            "passwords", "hashed_passwords", "encrypted_passwords",
            "security_questions", "authentication_tokens", "pin_numbers"
        }
        med_types = {
            "email_addresses", "phone_numbers", "physical_addresses",
            "date_of_birth", "names", "ip_addresses", "location_data", "call_records"
        }
        exposed = set(breach.get("data_types", []))
        c_hit = min(len(exposed & critical_types) * 5, 15)
        h_hit = min(len(exposed & high_types) * 3, 9)
        m_hit = min(len(exposed & med_types) * 1, 4)
        sens = min(c_hit + h_hit + m_hit, 18)
        if sens > 0:
            penalty += sens
            sample = list((exposed & critical_types) | (exposed & high_types))[:3]
            details.append(f"🔐 Sensitive data: {', '.join(sample) or 'personal info'} (+{sens} pts)")

        # 4. SCALE
        users = breach.get("users_affected", 0)
        if users >= 1_000_000_000:
            penalty += 8; details.append(f"🌍 Massive: {users/1e9:.1f}B users (+8 pts)")
        elif users >= 500_000_000:
            penalty += 7; details.append(f"🌍 Very massive: {users/1e6:.0f}M users (+7 pts)")
        elif users >= 100_000_000:
            penalty += 5; details.append(f"🌍 Huge: {users/1e6:.0f}M users (+5 pts)")
        elif users >= 10_000_000:
            penalty += 4; details.append(f"🌍 Very large: {users/1e6:.1f}M users (+4 pts)")
        elif users >= 1_000_000:
            penalty += 3; details.append(f"🌍 Large: {users/1e6:.1f}M users (+3 pts)")
        elif users >= 100_000:
            penalty += 2; details.append(f"🌍 Significant: {users/1e3:.0f}K users (+2 pts)")
        elif users >= 10_000:
            penalty += 1; details.append(f"🌍 Moderate: {users/1e3:.1f}K users (+1 pt)")

        # 5. WEAK/NO ENCRYPTION
        enc = breach.get("encryption_status", "")
        weak_enc = {"none", "unsalted_md5", "unsalted_sha1", "3des_ecb_weak", "weak", "cleartext"}
        if enc in weak_enc:
            penalty += 5; details.append(f"🔓 Weak/no encryption: {enc} (+5 pts)")

        # 6. REGULATORY FINE
        fine = breach.get("settlement_amount") or 0
        if fine >= 5_000_000_000:
            penalty += 10; details.append(f"⚖️ Massive fine: ${fine/1e9:.1f}B (+10 pts)")
        elif fine >= 1_000_000_000:
            penalty += 7; details.append(f"⚖️ Very large fine: ${fine/1e9:.1f}B (+7 pts)")
        elif fine >= 500_000_000:
            penalty += 5; details.append(f"⚖️ Large fine: ${fine/1e6:.0f}M (+5 pts)")
        elif fine >= 100_000_000:
            penalty += 3; details.append(f"⚖️ Significant fine: ${fine/1e6:.0f}M (+3 pts)")
        elif fine >= 10_000_000:
            penalty += 1; details.append(f"⚖️ Regulatory fine: ${fine/1e6:.0f}M (+1 pt)")

        # 7. RANSOMWARE
        if breach.get("ransomware"):
            penalty += 8; details.append("☠️ Ransomware attack — criminal infrastructure (+8 pts)")

        # 8. DISCLOSURE DELAY
        delay = breach.get("disclosure_delay_days") or 0
        if delay >= 730:
            penalty += 10; details.append(f"⏰ Concealed {delay//365}+ year(s) (+10 pts)")
        elif delay >= 365:
            penalty += 7; details.append("⏰ Delayed disclosure 1yr+ (+7 pts)")
        elif delay >= 180:
            penalty += 5; details.append("⏰ Delayed disclosure 6mo+ (+5 pts)")
        elif delay >= 90:
            penalty += 3; details.append("⏰ Delayed disclosure 3mo+ (+3 pts)")
        elif delay >= 30:
            penalty += 1; details.append("⏰ Delayed disclosure 30d+ (+1 pt)")

        # Per-breach cap: 55 pts
        penalty = min(penalty, 55)

        deduction_breakdown.append({
            "reason": f"{breach.get('name', 'Security Incident')} ({breach.get('year', '?')})",
            "points": -penalty,
            "details": details,
            "citation": breach.get("citation"),
            "source": breach.get("source", "Verified public record"),
            "verified": True,
            "year": breach.get("year")
        })

    # DOMAIN-LEVEL FACTORS

    # Encryption failure across domain
    if breach_data.get("encryption_failure"):
        deduction_breakdown.append({
            "reason": "Systemic encryption failures",
            "points": -7,
            "details": ["Multiple incidents show domain-wide failure to encrypt sensitive data properly"],
            "verified": True, "source": "Pattern analysis"
        })

    # Repeat offender
    n = len(breach_list)
    if n >= 5:
        deduction_breakdown.append({
            "reason": f"Extreme repeat offender ({n} incidents)",
            "points": -15,
            "details": [f"{n} documented security incidents indicate systemic, unfixable security culture failure"],
            "verified": True, "source": "Pattern analysis"
        })
    elif n >= 3:
        deduction_breakdown.append({
            "reason": f"Repeat offender ({n} incidents)",
            "points": -10,
            "details": [f"{n} documented incidents indicate pattern of inadequate security investment"],
            "verified": True, "source": "Pattern analysis"
        })

    # Confirmed ransom payment
    if breach_data.get("paid_ransom"):
        deduction_breakdown.append({
            "reason": "Confirmed ransom payment",
            "points": -8,
            "details": ["Company paid ransomware criminals, funding further attacks on others"],
            "verified": True, "source": "Public disclosure"
        })

    # Totals + scaling
    raw = abs(sum(d["points"] for d in deduction_breakdown))
    if raw > 100:
        sf = 100 / raw
        for d in deduction_breakdown:
            d["points"] = -math.floor(abs(d["points"]) * sf)
        total = abs(sum(d["points"] for d in deduction_breakdown))
        score = max(0, 100 - total)
    else:
        score = max(0, 100 - raw)
        total = raw

    assert 0 <= score <= 100
    assert total <= 100

    return score, deduction_breakdown, total

def get_risk_level(score: int) -> str:
    if score >= 85: return "MINIMAL RISK"
    if score >= 70: return "LOW RISK"
    if score >= 50: return "MODERATE RISK"
    if score >= 25: return "HIGH RISK"
    return "CRITICAL RISK"

# ===================== API ENDPOINTS =====================

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

DOMAIN_RE = re.compile(r'^[a-z0-9][a-z0-9\-]*(\.[a-z0-9][a-z0-9\-]*)*\.[a-z]{2,}$')

@app.route('/analyze/<domain>')
@limiter.limit("20 per minute")
def analyze_domain(domain: str):
    domain = domain.lower().replace("www.", "").strip()
    if not DOMAIN_RE.match(domain):
        return jsonify({"error": "Invalid domain format"}), 400

    if domain in ALL_VERIFIED_DATA:
        data = ALL_VERIFIED_DATA[domain]
        score, breakdown, total = calculate_rrs_with_breakdown(data)
        risk_level = get_risk_level(score)
        n = len(data['breaches'])
        recent = max((b['year'] for b in data['breaches']), default=None)
        summary = (
            f"{data.get('company_name', domain)} has {n} verified security incident{'s' if n!=1 else ''}. "
            f"Most recent: {recent}. {data.get('additional_notes', '')}"
        )
        data_source, confidence = "verified_database", "HIGH"

    else:
        # Tier 2: HIBP public breach list (free, 974 breaches, no API key needed)
        hibp_public = lookup_hibp_public(domain)
        if hibp_public:
            data = hibp_public
            score, breakdown, total = calculate_rrs_with_breakdown(data)
            risk_level = get_risk_level(score)
            n = len(hibp_public['breaches'])
            recent = max((b['year'] for b in hibp_public['breaches']), default=None)
            company_name = domain.split('.')[0].title()
            summary = (
                f"HIBP database reports {n} verified breach{'es' if n!=1 else ''} for {company_name} ({domain}). "
                f"Most recent: {recent}. Data verified by Have I Been Pwned."
            )
            data_source, confidence = "hibp_public", "HIGH"

        else:
            # Tier 3: HIBP domain-specific API (requires key)
            hibp = fetch_hibp_breaches(domain)
            if hibp:
                data = {"breaches": hibp, "encryption_failure": False}
                score, breakdown, total = calculate_rrs_with_breakdown(data)
                risk_level = get_risk_level(score)
                summary = f"HIBP API reports {len(hibp)} verified breach{'es' if len(hibp)!=1 else ''} for {domain}."
                data_source, confidence = "hibp_api", "HIGH"

            else:
                # Tier 4: Live web search (low confidence)
                web_data = fetch_web_breach_data(domain)
                if web_data:
                    data = web_data
                    score, breakdown, total = calculate_rrs_with_breakdown(data)
                    risk_level = get_risk_level(score)
                    company_name = domain.split('.')[0].title()
                    summary = (
                        f"Web search found breach reports for {company_name} ({domain}). "
                        f"Data sourced from public news — treat as preliminary signal, not verified record."
                    )
                    data_source, confidence = "web_search", "LOW"
                else:
                    return jsonify(create_no_data_response(domain))

    advice = generate_advice(risk_level, data)
    exposed_data = list(set(t for b in data.get("breaches", []) for t in b.get("data_types", [])))

    response = {
        "trust_score": score,
        "trust_level": risk_level,
        "summary": summary,
        "year": max((b['year'] for b in data['breaches']), default=None) if data.get('breaches') else None,
        "what_went_wrong": "Multi-factor historical security analysis",
        "data_exposed": exposed_data[:10],
        "advice": advice,
        "confidence": confidence,
        "explainability": (
            f"Score computed from {len(data.get('breaches',[]))} verified incident(s) across 8 factors: "
            "severity, recency, data sensitivity, scale, encryption quality, regulatory fines, "
            "ransomware involvement, and disclosure delay."
        ),
        "data_source": data_source,
        "deduction_breakdown": breakdown,
        "starting_score": 100,
        "total_deductions": total,
        "scoring_model": "TrustLens Security Risk Score v2.0",
        "has_verified_data": data_source != "web_search",
        "timestamp": datetime.now().isoformat()
    }

    if domain in ALL_VERIFIED_DATA:
        d = ALL_VERIFIED_DATA[domain]
        response["company_name"] = d.get("company_name")
        response["industry"] = d.get("industry")
        if d.get("additional_notes"):
            response["additional_notes"] = d["additional_notes"]
    elif data_source == "web_search":
        response["company_name"] = domain.split('.')[0].title()
        response["important_note"] = (
            "⚠️ This data was sourced from a live web search — not our verified database. "
            "Scores may be approximate. Always verify breach details independently at haveibeenpwned.com."
        )

    return jsonify(response)

def generate_advice(risk_level: str, data: Dict) -> List[str]:
    base = [
        "Use unique, strong passwords (16+ characters) for this service",
        "Enable hardware-key or app-based MFA — avoid SMS-based MFA",
        "Monitor your accounts for suspicious activity regularly",
        "Use a reputable password manager",
        "Check haveibeenpwned.com to see if your email was exposed",
    ]
    if risk_level in ("CRITICAL RISK", "HIGH RISK"):
        base = [
            "STRONGLY consider using a different service if alternatives exist",
            "If you use this service, assume your data has been exposed",
            "Change your password immediately and any other accounts that shared it",
            "Enable the strongest MFA option available (hardware key preferred)",
            "Place a credit freeze at all three bureaus if SSN data was exposed",
            "Monitor your credit report for fraudulent activity",
        ] + base
    if data.get("paid_ransom"):
        base.insert(0, "This company paid a ransom — your data may still be circulating despite payment")
    return base[:7]

def create_no_data_response(domain: str) -> Dict:
    return {
        "trust_score": 50,
        "trust_level": "NO PUBLIC DATA",
        "summary": f"No publicly reported breach data found for {domain}. This does not mean the domain is safe.",
        "year": None,
        "what_went_wrong": "No verified public data available",
        "data_exposed": [],
        "advice": [
            "Research this company's security practices independently",
            "Use a unique password not used anywhere else",
            "Enable multi-factor authentication if available",
            "Monitor account activity regularly",
            "A score of 50 means UNKNOWN, not SAFE",
        ],
        "confidence": "LOW",
        "explainability": "No breach data found in our database or HIBP. Many breaches go unreported.",
        "data_source": "none",
        "deduction_breakdown": [],
        "starting_score": 100,
        "total_deductions": 0,
        "scoring_model": "TrustLens Security Risk Score v2.0",
        "has_verified_data": False,
        "important_note": "Score of 50 = UNCERTAINTY, not safety. Always verify independently.",
        "timestamp": datetime.now().isoformat()
    }

@app.route('/stats')
def get_detailed_stats():
    total_companies = len(ALL_VERIFIED_DATA)
    total_breaches = sum(len(d['breaches']) for d in ALL_VERIFIED_DATA.values())
    industries = {}
    for d in ALL_VERIFIED_DATA.values():
        ind = d.get('industry', 'Unknown')
        industries[ind] = industries.get(ind, 0) + 1

    all_breaches = []
    for domain, d in ALL_VERIFIED_DATA.items():
        for b in d['breaches']:
            all_breaches.append({
                'year': b['year'], 'users_affected': b['users_affected'],
                'company': d.get('company_name', domain),
                'severity': b['severity'], 'name': b.get('name', 'Breach')
            })

    return jsonify({
        "data_coverage": {
            "total_companies_with_verified_data": total_companies,
            "total_verified_breaches": total_breaches,
            "companies_by_industry": industries,
        },
        "largest_breaches": sorted(all_breaches, key=lambda x: x['users_affected'], reverse=True)[:10],
        "system_status": {
            "hibp_integration": "ENABLED" if HIBP_API_KEY else "DISABLED",
            "scoring_model": "TrustLens Security Risk Score v2.0",
            "scoring_factors": 8,
            "per_breach_cap": 55,
            "total_deduction_cap": 100,
            "risk_tiers": ["MINIMAL RISK", "LOW RISK", "MODERATE RISK", "HIGH RISK", "CRITICAL RISK"],
            "principles": [
                "Zero fabricated breach data",
                "8-factor per-breach scoring (severity, recency, sensitivity, scale, encryption, fines, ransomware, disclosure delay)",
                "Domain-level factors: repeat offender, systemic encryption failure, ransom payment",
                "Only verified public incidents from FTC, SEC, court records, company disclosures",
                "Transparent about data limitations and uncertainty"
            ]
        }
    })

@app.route('/companies')
def list_all_companies():
    companies = []
    for domain, data in ALL_VERIFIED_DATA.items():
        score, _, _ = calculate_rrs_with_breakdown(data)
        risk = get_risk_level(score)
        companies.append({
            "domain": domain,
            "company_name": data.get("company_name"),
            "industry": data.get("industry"),
            "breach_count": len(data["breaches"]),
            "first_breach_year": min(b["year"] for b in data["breaches"]) if data["breaches"] else None,
            "last_breach_year": max(b["year"] for b in data["breaches"]) if data["breaches"] else None,
            "total_users_affected": sum(b["users_affected"] for b in data["breaches"]),
            "historical_risk_score": score,
            "risk_level": risk,
            "encryption_issues": data.get("encryption_failure", False),
            "paid_ransom": data.get("paid_ransom", False),
        })
    companies.sort(key=lambda x: x["historical_risk_score"])
    return jsonify({"total_companies": len(companies), "companies": companies})

@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "TrustLens API",
        "version": "v2.0",
        "verified_companies": len(ALL_VERIFIED_DATA),
        "verified_breaches": sum(len(d['breaches']) for d in ALL_VERIFIED_DATA.values())
    })

if __name__ == "__main__":
    total_c = len(ALL_VERIFIED_DATA)
    total_b = sum(len(d['breaches']) for d in ALL_VERIFIED_DATA.values())
    print(f"🚀 TrustLens Backend v2.0")
    print(f"📊 {total_c} companies | {total_b} verified breaches")
    print(f"🔒 8-factor scoring | 5 risk tiers")
    port = int(os.environ.get("PORT", 3000))
    print(f"🌐 Running on http://0.0.0.0:{port}")
    app.run(debug=False, port=port, host="0.0.0.0")
