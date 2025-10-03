# Certi-AI: AI-Powered Certificate Automation System for EventEye

## 🌟 Overview

*Certi-AI* is a robust, automated system built for the EventEye platform to streamline the process of generating, validating, and distributing thousands of personalized participant certificates. It uses AI (Natural Language Processing) techniques to ensure high accuracy in participant data before issuance.

This project is built using *Python (Flask), **PostgreSQL* for data management, and *WeasyPrint* for secure PDF generation.

---

## 🚀 Features

* *Bulk Certificate Generation:* Generates personalized PDF certificates instantly from a data file (CSV/Excel).
* *AI Name Validation:* Uses fuzzy matching and standardization to flag potential spelling/formatting errors in names.
* *Organizer Review Dashboard:* Provides an interface for manual review and approval of AI-flagged names.
* *Secure QR Codes:* Embeds a unique, verifiable QR code on each certificate for online authenticity checks.
* *Bulk Distribution:* Prepares certificates for mass distribution via Email API (e.g., SendGrid integration).
* *Delivery Status Tracking:* Tracks the final delivery status (Delivered, Bounced, Pending).

---

## 🛠️ Technology Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| *Backend/API* | *Python 3.11+, Flask* | Core application logic and routing. |
| *Database* | *PostgreSQL* | Stores participant data, validation queues, and delivery logs. |
| *AI/Validation* | *FuzzyWuzzy, Python Standard Lib* | Name standardization and typo detection. |
| *PDF Generation* | *WeasyPrint, Jinja2* | Converts HTML templates to high-quality PDF certificates. |
| *Security* | *UUID, QR Code Library* | Generates unique IDs and scannable QR codes. |

---

## 📦 Local Setup Guide

Follow these steps to set up the project on your local machine using *VS Code*.

### 1. Prerequisites

* Python 3.10+ installed.
* PostgreSQL server running locally (Port 5432).
* VS Code with the Python and PostgreSQL Extensions installed.

### 2. Clone Repository and Environment Setup

```bash
# 1. Clone the repository (if using Git)
# git clone <repository-url>
# cd certi-ai-project

# 2. Create and activate the virtual environment
python -m venv .venv
# On Mac/Linux:
source .venv/bin/activate
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
# NOTE: WeasyPrint may require external dependencies like Pango on Linux/Mac.
pip install -r requirements.txt
