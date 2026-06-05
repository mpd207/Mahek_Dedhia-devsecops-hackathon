# Git Security Remediation Report

Git is a version control system designed to preserve a complete, immutable history of all project changes, where every commit represents a full snapshot of the repository at a specific point in time. When a developer deletes a secret from a file and creates a new commit, Git merely records the removal of the secret in the latest snapshot while keeping the previous commit history completely intact. Because those older commits still contain the hardcoded credentials, anyone who clones the repository can easily check out or inspect the historical commits to retrieve the secrets. To permanently remove a leaked credential, the repository history must be rewritten using tools like `git-filter-repo` or the BFG Repo-Cleaner to purge the file's historical contents.

## Challenge 2: Vulnerability Analysis

### 1. Command Injection (os.system)
Using `os.system()` with unsanitized user inputs exposes the application to Command Injection vulnerabilities because it spawns a shell to execute the command string. An attacker can append system commands using shell metacharacters (such as `;`, `&&`, or `|`) inside the `host` parameter. For example, passing `127.0.0.1; cat /etc/passwd` would cause the server to execute the ping command followed by reading the sensitive password file. This enables unauthorized remote code execution, allowing attackers to download malware, manipulate system files, or compromise the entire host operating system.

### 2. SQL Injection (Raw Query Concatenation)
Concatenating raw user inputs directly into SQL query strings leads to SQL Injection vulnerabilities because the database interpreter cannot distinguish between the query structure and user data. An attacker can craft malicious inputs containing SQL syntax elements, such as quotes or boolean conditions, to alter the database command's execution path. For example, supplying the username `' OR '1'='1` breaks out of the string literal and changes the condition to always true, returning all users in the database. Attackers can leverage this to bypass authentication, dump sensitive database records, or even modify and delete critical application data.

### 3. Insecure Deserialization (pickle.loads)
Using Python's `pickle.loads()` to deserialize data from untrusted requests is highly dangerous because the `pickle` format is inherently unsafe. When deserializing an object, Python executes the class's `__reduce__` method, which is intended to define how the object should be reconstructed. An attacker can construct a malicious serialized byte payload that overrides `__reduce__` to invoke arbitrary Python commands or system processes (e.g., executing shell commands using `os.system`). Upon receiving and processing this payload, the Flask application will execute the attacker's code, leading to instant, full remote code execution under the privileges of the running application process.

## Challenge 3: Container Hardening Analysis

The following table summarizes the security hardening improvements implemented in the `Dockerfile` for the containerized Flask application:

| Change made | What it prevents |
| :--- | :--- |
| **Use `python:3.11-slim` base image** | Prevents large image bloat and the inclusion of unnecessary OS tools and packages, significantly minimizing the overall attack surface and vulnerability surface area. |
| **Create and run as a non-root `appuser`** | Prevents container breakout exploits and unauthorized write access to container systems, reducing the impact of potential application-level compromises. |
| **Copy only required files (`app.py`, `requirements.txt`)** | Prevents accidental leakage of local development configuration files, secrets (such as `.env`), or code metadata (such as `.git`) into the container filesystem. |
| **Pin dependencies in `requirements.txt`** | Prevents supply chain attacks and build instability from untrusted or breaking upstream package releases. |
| **Install packages with `--no-cache-dir`** | Prevents cache directories and transient package installer leftovers from persisting in the image layers, ensuring a leaner footprint. |

## Challenge 4: Infrastructure Misconfigurations & Threats

The following threat table maps critical Terraform/IaC misconfigurations identified by Checkov in the insecure configuration to their corresponding real-world attack vectors:

| Checkov Rule ID | Misconfiguration | Real-world attack it enables |
| :--- | :--- | :--- |
| **CKV_AWS_20** | S3 Bucket ACL allows public read access (`public-read`). | **Data Exfiltration:** Attackers can publicly query the S3 bucket to download proprietary source code, application assets, configurations, and sensitive customer or PII data without requiring AWS credentials. |
| **CKV_AWS_21** | S3 Bucket versioning is disabled or not configured. | **Data Loss and Ransomware:** If an attacker gains access to delete or modify objects, or if there is accidental data corruption, there is no historical log of previous object versions to restore from, resulting in permanent data loss. |
| **CKV_AWS_24** | Security group ingress rule allows SSH access (port 22) from all IPs (`0.0.0.0/0`). | **Server Compromise:** Malicious bots and actors can locate the open port and launch automated brute-force, credential stuffing, or exploit scanner attacks directly against the server, leading to host takeover. |
| **CKV_AWS_62** | IAM policy statement allows wildcard actions and resources (`Action = ["*"]`, `Resource = ["*"]`). | **Complete Account Takeover (Privilege Escalation):** If credentials associated with this policy are leaked or stolen, the attacker gains absolute administrative access to the AWS account, allowing them to delete infrastructure, steal databases, or deploy unauthorized crypto-mining workloads. |
| **CKV2_AWS_6** | S3 Bucket is missing the `aws_s3_bucket_public_access_block` resource. | **Accidental Public Exposure:** Future modifications to the bucket policies or object-level ACLs (by automated CI/CD tools or human operators) could inadvertently expose private objects to the public internet, lacking a centralized account/bucket level guardrail. |
| **CKV_AWS_18** | S3 Bucket has access logging disabled. | **Undetected Malicious Activity:** Without access logging, security teams cannot perform post-incident audits or forensics to identify who accessed what data and when, allowing attackers to exfiltrate data silently. |

