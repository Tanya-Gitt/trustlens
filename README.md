# TrustLens v1.0 - Historical Security Risk Analysis

A modern, transparent security risk analysis tool that scores websites based on verified public data breaches. Built with Flask (backend) and vanilla JavaScript (frontend) with cyberpunk UI.

## 🎯 Key Features

- **Historical Security Risk Score**: Analyzes verified public incidents only
- **Transparent Scoring**: Clear breakdown of all deductions
- **Capped Scoring System**: Per-breach cap (50 pts) and total cap (100 pts) for fairness
- **Real Breach Data**: Uses verified public sources (HaveIBeenPwned, FTC, etc.)
- **Unknown Domain Handling**: Honest uncertainty scoring (50 = unknown, not safe)
- **Beautiful UI**: Cyberpunk aesthetic with real-time analysis
- **Mathematical Rigor**: Backend computes everything, frontend only displays

## 📊 Scoring Model

```
Starting Score: 100 (no known incidents)
Per-Breach Deduction: 10-50 points (capped at 50)
Total Maximum Deduction: 100 points
Final Score Range: 0-100
```

### Deduction Factors

1. **Severity** (10-35 points)
   - Critical: 35 pts
   - High: 25 pts
   - Medium: 15 pts
   - Low: 10 pts

2. **Recency** (0-10 points)
   - < 1 year: 10 pts
   - 1-3 years: 5 pts
   - 3-5 years: 2 pts
   - > 5 years: 0 pts (historical)

3. **Data Sensitivity** (0-10 points)
   - Passwords, SSN, financial, health data
   - 2 pts per sensitive category

4. **Scale** (0-3 points)
   - > 10M users: 3 pts
   - > 1M users: 2 pts
   - > 100K users: 1 pt

5. **Encryption Failure** (5 points)
   - Domain-wide encryption issues

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.8+
pip (Python package manager)
```

### Installation

1. **Clone or extract the project**
   ```bash
   cd trustlens
   ```

2. **Install backend dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Run the backend server**
   ```bash
   python backend/server.py
   ```
   
   Expected output:
   ```
   🚀 TrustLens Backend v1.0 - HONEST EDITION
   📊 N companies with verified breach data
   💾 N verified breaches
   🚀 Running on http://0.0.0.0:3000
   ```

4. **Open in browser**
   ```
   http://localhost:3000
   ```

5. **Test with example domains**
   - facebook.com
   - linkedin.com
   - twitter.com
   - google.com

## 🧪 Verification

Run the verification script to validate all invariants:

```bash
python verify_final.py
```

This tests:
- ✅ Per-breach cap enforcement (max 50 pts)
- ✅ Total cap enforcement (max 100 pts)
- ✅ Score range validation (0-100)
- ✅ Mathematical consistency
- ✅ API contract compliance
- ✅ Unknown domain handling

## 🏗️ Project Structure

```
trustlens/
├── backend/
│   ├── server.py              # Flask server & API
│   ├── requirements.txt       # Python dependencies
│   └── static/
│       └── index.html         # Served by Flask (placeholder)
├── trustlens-frontend/        # React + TypeScript frontend
│   ├── src/
│   │   ├── services/api.ts    # Typed API client
│   │   └── components/        # UI components
│   └── package.json
├── test_comprehensive.py      # End-to-end test suite
└── verify_final.py            # Offline invariant verification
```

## 📡 API Reference

### Analyze Domain
```
GET /analyze/<domain>
```

**Parameters:**
- `domain` (string): Domain name (e.g., "facebook.com", "example.com")

**Response:**
```json
{
  "trust_score": 45,
  "trust_level": "MODERATE RISK",
  "summary": "Multiple security incidents...",
  "year": 2021,
  "what_went_wrong": "Historical breach analysis",
  "data_exposed": ["profiles", "emails", "phone_numbers"],
  "advice": ["Use unique passwords", "Enable 2FA", ...],
  "confidence": "HIGH",
  "explainability": "Score based on 2 verified breaches...",
  "deduction_breakdown": [
    {
      "reason": "Breach (2021)",
      "points": -25,
      "details": ["High severity breach", "Recent (1-3 years)", ...]
    }
  ],
  "starting_score": 100,
  "total_deductions": 55,
  "scoring_model": "Historical Security Risk Score"
}
```

### Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "TrustLens API",
  "version": "v1.0"
}
```

## 🔐 Security Principles

1. **Verified Data Only**: No speculation or assumptions
2. **Transparent Scoring**: Complete breakdown of all calculations
3. **Conservative Estimates**: Unknown domains scored as 50 (uncertain, not safe)
4. **Historical Focus**: Analyzes past incidents, not current security
5. **Mathematical Integrity**: Caps and bounds enforced via assertions
6. **Honest Disclaimers**: Clear about limitations and scope

## 💡 Key Design Decisions

### Why Caps?
- **Per-breach cap (50 pts)**: Prevents extreme outliers from dominating
- **Total cap (100 pts)**: Ensures meaningful differentiation across range
- **Proportional scaling**: Uses `math.floor()` to ensure scaled total never exceeds 100

### Why Unknown = 50?
- **Not 100**: We can't say it's safe without data
- **Not 0**: We can't say it's compromised without incidents
- **Middle ground**: Reflects genuine uncertainty

### Why Backend Computes Everything?
- **Prevents frontend manipulation**: No client-side scoring tricks
- **Mathematical integrity**: Single source of truth
- **Auditability**: Clear computation path for verification

## 🔧 Configuration

### Add New Breach Data

Modify `VERIFIED_BREACH_DATABASE` in `backend/server.py`:

```python
"newsite.com": {
    "breaches": [
        {
            "year": 2023,
            "severity": "high",
            "data_types": ["emails", "passwords"],
            "users_affected": 5000000
        }
    ],
    "sources": ["HaveIBeenPwned", "Security Research"],
    "encryption_failure": False
}
```

## 📈 Example Scores

| Domain | Score | Level | Reason |
|--------|-------|-------|--------|
| google.com | 80 | LOW RISK | 1 minor historical incident |
| twitter.com | 65 | MODERATE | 1 high-severity incident (2020) |
| linkedin.com | 30 | HIGH RISK | Critical 2012 breach + 2021 incident |
| facebook.com | 20 | HIGH RISK | Multiple breaches including 2021 incident |
| newsite.com | 50 | UNKNOWN | No public breach data |

## 🎨 UI Features

- **Animated Cyberpunk Background**: Particle effects and gradients
- **Real-time Analysis**: Instant scoring with smooth animations
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Dark Mode**: Eye-friendly cyberpunk theme
- **Color-Coded Results**: Green (safe), yellow (moderate), red (risk)
- **Detailed Breakdowns**: See exactly why a score was given

## 🐛 Troubleshooting

### "Cannot connect to server"
- Verify Flask is running: `python backend/server.py`
- Check port 3000 is not blocked (set `PORT` env var to override)
- Try `http://localhost:3000` in browser

### "Invalid response from server"
- Check console for error messages
- Verify backend is running and responding
- Try the health endpoint: `http://localhost:3000/health`

### Scores don't match verification
- Run `python verify_final.py` to validate invariants
- Ensure `math.floor()` is used in scaling logic (prevents scaled total exceeding 100)
- Check `calculate_rrs_with_breakdown()` function

## 📝 API Contract v1.0

**Locked Fields** (never change between versions):
- `trust_score`: int (0-100)
- `trust_level`: string
- `starting_score`: 100 (always)
- `total_deductions`: positive number
- `scoring_model`: "Historical Security Risk Score"
- `deduction_breakdown`: array with negative points

## 🚢 Deployment

### Local Testing
```bash
python backend/server.py
# Then open http://localhost:3000
```

### Docker (Optional)
```dockerfile
FROM python:3.10
WORKDIR /app
COPY . .
RUN pip install -r backend/requirements.txt
EXPOSE 3000
CMD ["python", "backend/server.py"]
```

Build and run:
```bash
docker build -t trustlens .
docker run -p 3000:3000 trustlens
```

## 📄 License

Built for portfolio and educational purposes.

## 🤝 Contributing

This is a demonstration project. For improvements:
1. Verify against real breach databases
2. Add more domains to VERIFIED_BREACH_DATABASE
3. Enhance UI/UX
4. Add admin panel for data management
5. Implement caching for better performance

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Run verification script
3. Review backend console output
4. Examine network requests in browser DevTools

---

**TrustLens v1.0** - Making security risk transparent since 2024
