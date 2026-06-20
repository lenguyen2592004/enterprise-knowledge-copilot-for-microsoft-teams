"""Sample data loader for demonstration."""
import logging
from pathlib import Path

from src.config import settings
from src.rag.engine import get_rag_engine
from src.document_loaders import load_documents

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_sample_documents():
    """Create sample enterprise documents for demo."""
    data_dir = Path(settings.DATA_DIR)
    data_dir.mkdir(parents=True, exist_ok=True)
    
    documents = [
        ("hr_policy.txt", """
COMPANY HR POLICY - 2024

1. WORKING HOURS AND ATTENDANCE
Standard working hours: 9:00 AM - 6:00 PM, Monday to Friday.
Lunch break: 1 hour (12:00 PM - 1:00 PM).
Flexible hours: Core hours 10:00 AM - 4:00 PM, total 8 hours/day.
Overtime: Must be pre-approved by manager. Compensated at 1.5x rate.

2. LEAVE ENTITLEMENTS
Annual Leave: 15 days (increases to 20 after 3 years).
Sick Leave: 10 days per year (medical certificate required after 2 days).
Emergency Leave: 3 days per year for urgent personal matters.
Maternity Leave: 6 months (full pay for first 3 months).
Paternity Leave: 2 weeks (full pay).
Parental Leave: Additional 6 months unpaid.

3. REMOTE WORK POLICY
Hybrid model: Up to 3 days remote per week.
Equipment: Company provides laptop, monitor, and ergonomic chair.
Security: VPN required, screen lock after 5 minutes.
Availability: Must be reachable during core hours.

4. PERFORMANCE MANAGEMENT
Reviews: Quarterly check-ins, annual formal review.
Goals: OKRs set at beginning of each quarter.
Feedback: 360-degree feedback from peers, managers, subordinates.
Promotions: Based on performance, potential, and business needs.

5. CODE OF CONDUCT
Respect: Treat all colleagues with dignity and respect.
Confidentiality: Protect company and client information.
Conflict of Interest: Disclose any potential conflicts.
Gifts: No gifts over $100 from vendors or clients.
"""),
        ("it_security_policy.txt", """
IT SECURITY POLICY - 2024

1. ACCESS CONTROL
Authentication: Multi-factor authentication (MFA) required for all systems.
Password Policy: Minimum 14 characters, changed every 90 days.
Privileged Access: Admin accounts require additional approval and logging.
Offboarding: Access revoked within 24 hours of termination.

2. DATA PROTECTION
Classification Levels:
  - Public: No restrictions
  - Internal: Company employees only
  - Confidential: Need-to-know basis, NDAs required
  - Restricted: Executive approval, encryption required

Encryption: All data at rest (AES-256) and in transit (TLS 1.3).
Backup: Daily backups, 30-day retention, tested monthly.
DLP: Data Loss Prevention tools monitor file transfers.

3. DEVICE MANAGEMENT
MDM: All devices must enroll in Mobile Device Management.
Updates: Critical patches within 48 hours, regular updates weekly.
Screen Lock: 5-minute timeout, complex PIN or biometrics.
Lost Devices: Report immediately, remote wipe capability.

4. NETWORK SECURITY
Firewall: Default deny, explicit allow rules.
VPN: Required for all remote access, split tunneling disabled.
WiFi: Separate networks for guests, IoT, and corporate.
Monitoring: 24/7 SOC monitoring, anomaly detection.

5. INCIDENT RESPONSE
Reporting: Report suspected incidents within 1 hour.
Severity Levels: Critical (data breach), High (system compromise), Medium (malware), Low (policy violation).
Response Time: Critical - 15 minutes, High - 1 hour, Medium - 4 hours.
Communication: IT Security team contact: security@company.com, +1-800-SEC-HELP.

6. COMPLIANCE
Standards: ISO 27001, SOC 2 Type II, GDPR, CCPA.
Audits: Annual third-party penetration testing.
Training: Mandatory security awareness training quarterly.
"""),
        ("employee_benefits.txt", """
EMPLOYEE BENEFITS GUIDE - 2024

1. HEALTH INSURANCE
Medical: Comprehensive coverage including dental and vision.
Providers: Blue Cross Blue Shield (PPO), Kaiser (HMO).
Coverage: Employee 100%, Spouse 80%, Children 80%.
Wellness: Annual health screenings, gym membership subsidy ($50/month).
Mental Health: EAP program, 10 free counseling sessions/year.

2. RETIREMENT
401(k): Company match 6% of salary.
Vesting: 3-year graded schedule (33% per year).
Financial Planning: Free consultation with advisors.

3. PROFESSIONAL DEVELOPMENT
Training Budget: $2,500/year per employee.
Certifications: Reimbursed upon completion (AWS, Azure, PMP, etc.).
Conference: One major conference per year (up to $3,000).
Tuition: Up to $5,000/year for approved degree programs.

4. WORK-LIFE BALANCE
Flexible Hours: Core hours 10 AM - 4 PM.
Remote Work: Up to 3 days/week after 6-month probation.
Sabbatical: 3 months unpaid after 5 years of service.
Parental Support: On-site daycare, backup care subsidy.

5. ADDITIONAL PERKS
Meals: Free lunch on Wednesdays, stocked kitchen.
Transportation: Pre-tax transit benefit, EV charging stations.
Holidays: 12 paid holidays + 2 floating holidays.
Volunteering: 2 paid days/year for community service.
"""),
        ("project_management.txt", """
PROJECT MANAGEMENT FRAMEWORK

1. METHODOLOGY
Primary: Agile (Scrum) with 2-week sprints.
Scaling: SAFe for large programs.
Documentation: Confluence for all project docs.
Version Control: Git with GitFlow branching strategy.

2. ROLES AND RESPONSIBILITIES
Product Owner: Define backlog, prioritize features, accept stories.
Scrum Master: Facilitate ceremonies, remove blockers, coach team.
Development Team: Self-organizing, cross-functional, 5-9 members.
Stakeholders: Provide feedback, attend sprint reviews.

3. CEREMONIES
Daily Standup: 15 minutes, same time, same place.
Sprint Planning: 2 hours per week of sprint.
Sprint Review: Demo working software to stakeholders.
Retrospective: What went well, what to improve, action items.
Backlog Refinement: Weekly, 1-2 hours.

4. DEFINITION OF DONE
Code complete and reviewed.
Unit tests written and passing (80% coverage minimum).
Integration tests passing.
Documentation updated.
PO acceptance criteria met.
Deployed to staging environment.

5. TOOLS
Project Management: Jira for tracking, Confluence for docs.
Communication: Slack for daily, Teams for meetings.
CI/CD: GitHub Actions, Azure DevOps (for enterprise clients).
Monitoring: Datadog, PagerDuty for alerts.

6. RISK MANAGEMENT
Register: Maintain risk register with probability and impact.
Review: Weekly during sprint planning.
Escalation: Project risks to PMO, technical risks to Engineering Lead.
Mitigation: Proactive strategies for top 3 risks each sprint.
"""),
        ("data_governance.txt", """
DATA GOVERNANCE POLICY

1. DATA OWNERSHIP
Data Stewards: Business owners responsible for data quality.
Data Custodians: IT team managing technical infrastructure.
Data Users: Employees with approved access needs.

2. DATA QUALITY
Dimensions: Accuracy, Completeness, Consistency, Timeliness, Validity.
Metrics: Monthly data quality scores by domain.
Remediation: Automated alerts, manual review processes.

3. MASTER DATA MANAGEMENT
Customer Data: Single source of truth in CRM.
Product Data: Centralized product catalog.
Reference Data: Standardized codes and classifications.

4. METADATA MANAGEMENT
Business Glossary: Standardized terms and definitions.
Data Catalog: Automated discovery and classification.
Lineage: Track data flow from source to consumption.

5. PRIVACY AND COMPLIANCE
GDPR: Right to access, rectification, erasure, portability.
CCPA: Consumer rights to know, delete, opt-out.
Data Retention: Defined by data classification.
Anonymization: PII masked in non-production environments.

6. DATA ARCHITECTURE
Lakehouse: Delta Lake on cloud storage.
Ingestion: Batch (nightly) and streaming (real-time).
Processing: Spark for transformation, dbt for analytics.
Consumption: BI tools, ML platforms, APIs.
"""),
    ]
    
    for filename, content in documents:
        file_path = data_dir / filename
        file_path.write_text(content.strip())
        logger.info(f"Created sample document: {filename}")
    
    return data_dir


def main():
    """Load sample data into vector store."""
    print("Creating sample enterprise documents...")
    data_dir = create_sample_documents()
    
    print(f"Loading documents from {data_dir}...")
    documents = load_documents(str(data_dir))
    
    print(f"Indexing {len(documents)} documents...")
    engine = get_rag_engine()
    engine.index_documents(documents)
    
    print("✅ Sample data loaded successfully!")
    print(f"   Documents: {len(documents)}")
    print(f"   Vector Store: {settings.VECTOR_STORE_TYPE}")
    print(f"   LLM: {settings.LLM_PROVIDER}")
    
    # Test query
    print("\n🧪 Testing with sample query...")
    result = engine.query("What is the company's remote work policy?")
    print(f"Q: What is the company's remote work policy?")
    print(f"A: {result['answer'][:200]}...")


if __name__ == "__main__":
    main()
