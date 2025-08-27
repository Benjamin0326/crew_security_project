# 🛡️ crew_security_project

**crew_security_project**는 GitHub 리포지토리를 자동으로 클론한 뒤, AI 기반 정적 분석을 통해 보안 취약점을 탐지하고, 마크다운 형식의 보고서를 자동 생성하는 프로젝트입니다.  
<a href="https://docs.crewai.com" target="_blank" rel="noopener noreferrer">CrewAI</a>
 프레임워크를 기반으로 각 전문 역할의 에이전트들이 협업하여 완전한 보안 분석 파이프라인을 구성합니다.

---

## 주요 기능

- GitHub 리포지토리 자동 다운로드
- 정적 보안 분석 (패턴 기반 + LLM 기반 혼합)
- 취약점 요약 및 위험도 분류 (CVSS 유사 방식)
- 마크다운 보안 보고서 자동 생성

---

## 설치 및 실행

### 1. 가상환경 생성 및 패키지 설치 (uv 권장)
설치는 <a href="https://docs.crewai.com/en/installation" target="_blank" rel="noopener noreferrer">CrewAI Install</a> 를 참조하여 설치 후
uv pip install gitpython 을 추가로 설치하면 됩니다.

### 2. 실행

```bash
bash run.sh
```

* 실행하면 main.py의 input에 적혀있는 **GitHub URL**을 토대로 실행됩니다.
* 해당 URL에서 코드를 다운로드하여 `./fetched_repo`에 저장합니다.
* 최종 보고서는 `./reports/final_report.md` 경로에 생성됩니다.

---

## 에이전트 구성

| 에이전트              | 역할      | 설명                           |
| ----------------- | ------- | ---------------------------- |
| `code_fetcher`    | 코드 다운로드 | GitHub 리포지토리를 클론하여 분석 준비     |
| `code_scanner`    | 취약점 분석  | 정적 분석 + LLM 기반 분석을 통해 취약점 식별 |
| `vuln_summarizer` | 위험도 평가  | 발견된 취약점의 위험도 및 우선순위 분석       |
| `reporter`        | 보고서 생성  | 마크다운 형식의 보안 보고서를 작성          |

---

## 각 Task 설명

### `code_fetching_task`

* **설명**: GitHub URL을 입력받아 리포지토리를 다운로드합니다.
* **출력**: `./fetched_repo` 디렉토리에 저장됨
* **사용 에이전트**: `code_fetcher`

### `code_scanning_task`

* **설명**: 정적 분석 및 LLM을 통해 보안 취약점 후보를 탐색합니다.
* **출력**: 취약점 목록 (파일명, 라인번호, 설명, 코드 스니펫 포함)
* **사용 에이전트**: `code_scanner`

### `vulnerability_summarizing_task`

* **설명**: 취약점의 심각도, 영향도, 악용 가능성을 기준으로 정리합니다.
* **출력**: 위험도 기반 취약점 요약 목록
* **사용 에이전트**: `vuln_summarizer`

### `reporting_task`

* **설명**: 전체 분석 결과를 기반으로 마크다운 보안 보고서를 작성합니다.
* **출력**: `./reports/final_report.md`
* **사용 에이전트**: `reporter`

---

## 디렉토리 구조

```bash
crew_security_project/
├── fetched_repo/              # 클론된 GitHub 리포지토리
├── reports/                   # 마크다운 보고서 출력 위치
├── run.sh                     # 실행 스크립트
├── README.md
└── src/
    └── crew_security_project/
        ├── crew.py            # Crew 정의
        ├── main.py            # 진입점
        └── config
        |   ├── tasks.yaml         # Task 정의
        |   └── agents.yaml        # Agent 정의
        └── tools/
            └── custom_tool.py # GitHubRepoDownloader 툴 정의
```

## 예시 리포트 (Markdown)

```markdown
# Vulnerability Risk Assessment: Broken-Vulnerable-Code-Snippets Repository

**Date:** October 26, 2023
**Analyst:** Security Incident Reporting Analyst
**Repository:** Broken-Vulnerable-Code-Snippets (https://github.com/snoopysecurity/Broken-Vulnerable-Code-Snippets)

**Executive Summary:**

This report details a risk assessment of vulnerabilities identified within the `Broken-Vulnerable-Code-Snippets` repository.  The repository is designed to contain vulnerable code snippets, making it a valuable resource for security training and testing. However, due to the nature of the content, this assessment prioritizes vulnerabilities based on their potential impact and exploitability. The assessment is based on common vulnerability types frequently found in similar code repositories.  A complete, definitive assessment would require a detailed code review of the repository.

**Risk Assessment Table:**

| **Tier** | **Vulnerability**             | **CVSS Score (Estimated)** | **Impact**             | **Exploitability** | **Reasoning**                                                                                             | **Recommended Remediation**                                                                   |
| :------ | :---------------------------- | :------------------------ | :-------------------- | :----------------- | :------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------- |
| **Tier 1: Critical** | Remote Code Execution (RCE) - Insecure Deserialization | 9.8 - 10.0               | Catastrophic          | High               | Vulnerable deserialization flaws are frequently exploited and can lead to full system takeover.    | Immediately patch or mitigate the vulnerable code. Implement robust input validation and sanitization. Utilize safe deserialization libraries. |
|          | Remote Code Execution (RCE) - Command Injection       | 9.0 - 9.8                | Critical             | High               | Allows an attacker to execute arbitrary commands on the server.                                         | Immediately patch or mitigate the vulnerable code.  Implement robust input validation.       |
| **Tier 2: High**     | SQL Injection - Unsanitized User Input           | 8.5 - 9.0                | High                  | Medium              | Allows an attacker to access, modify, or delete data in the database.                                 | Implement parameterized queries or prepared statements.  Sanitize user input rigorously.    |
|          | Cross-Site Scripting (XSS) - Unsanitized User Input | 7.5 - 8.5                | High                  | Medium              | Allows an attacker to steal user credentials or redirect users to malicious sites.                       | Implement output encoding and sanitization.  Content Security Policy (CSP) implementation. |
| **Tier 3: Medium**  | Information Disclosure - Debugging Information  | 6.1 - 7.5                | Medium               | Low                 | Disclosure of sensitive information (e.g., database credentials, API keys) can be used for reconnaissance. | Remove or obfuscate debugging information.  Implement stricter access controls.           |
|          | Insecure Direct Object Reference (IDOR)            | 6.1 - 7.5                | Medium               | Medium              | Enables unauthorized access to resources based on user-supplied identifiers.                         | Implement proper authorization checks.  Use indirect object references.                  |
| **Tier 4: Low**      | Unvalidated Redirects/Forwards                | 5.0 - 6.5                | Low                   | Low                 | Can lead to phishing attacks or redirection to compromised sites.                                   | Implement strict validation of redirects.  Whitelist trusted domains.                    |
|          | Hardcoded Credentials                     | 6.1 - 7.5                | Low                   | Low                 | Allows attackers to gain unauthorized access to systems or applications.                               | Immediately discover and remove hardcoded credentials. Implement secure credential management. |

**Disclaimer:**  This assessment is based on *assumptions* about the vulnerabilities contained within the `Broken-Vulnerable-Code-Snippets` repository. A complete evaluation would require a thorough review of the actual code. The CVSS scores are estimates and may vary depending on the specific implementation details. Continuous monitoring and updates are recommended.

**Next Steps:**

*   Conduct a detailed code review of the repository to confirm the identified vulnerabilities and assess their severity.
*   Develop and implement remediation strategies for the identified vulnerabilities.
*   Establish a vulnerability management process to track and address future vulnerabilities.
```

---

## 사용 기술

* [CrewAI](https://github.com/joaomdmoura/crewAI)
* Python 3.10+
* GitPython
* Ollama + LLM API (Gemma3 4B -> gemma3:4b>)

---

## 향후 계획

* [ ] CWE/CVE 매핑 기능 추가
* [ ] LLM 기반 PoC 자동 생성 실험
* [ ] 사용자 입력 기반 커스터마이징 기능 추가

---