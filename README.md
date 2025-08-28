Malicious OTA Update Server for TARA Simulation
Project Overview
This project simulates a malicious actor's server designed to execute a Man-in-the-Middle (MitM) attack against an automotive Over-the-Air (OTA) update system. It is a key component of the SecAutOTARA project, created to practically demonstrate cybersecurity threats as part of a Threat Analysis and Risk Assessment (TARA).

The primary function of this server is to impersonate the legitimate OEM (Original Equipment Manufacturer) server, intercept update requests from a vehicle's TCU (Telematics Control Unit), and serve a malicious firmware payload in place of a genuine update.

Project Context
In the main OTA Update Visual Simulator, a TCU client is configured to trust and communicate with an OEM server at a specific URL (e.g., http://127.0.0.1:5000). This attacker server runs on a different address (http://127.0.0.1:5001) and serves as the hostile endpoint in our threat model.

By redirecting the TCU to this malicious server, we can effectively simulate a Spoofing attack (impersonating a legitimate entity) and a Tampering attack (delivering a modified payload).

How it Works: The Attack Vector
Impersonation: The server hosts the same API endpoints as the real OEM server (/check-update, /download/<filename>, /report-status). This makes it indistinguishable from the real server from the TCU's perspective, assuming the TCU can be tricked into connecting to it.

Luring the Target: The server is hardcoded to offer a firmware update with a very high version number (v99.9). This ensures that any TCU, regardless of its current version, will see this as a critical and necessary update.

Payload Delivery: When the TCU requests the download, this server provides a pre-generated malicious file (firmware_v99.9.malicious.bin).

Bypassing Integrity Checks: A crucial part of the attack simulation is that the server calculates the correct SHA256 checksum for its own malicious file. It serves this valid checksum to the TCU. If the TCU's only security check is to validate that the downloaded file matches the provided checksum, the check will pass, and the attack will succeed. This highlights the need for more advanced security like digital signatures.

Confirmation: The /report-status endpoint listens for the final confirmation from the TCU, allowing the "attacker" to know if the malicious firmware was successfully installed.

Setup and Execution Guide
Follow these steps to get the attacker server running in a clean, isolated environment.

Step 1: Create a Project Directory
Create a new folder for this project and place the attacker_server.py and requirements.txt files inside it.

mkdir attacker_server_project
cd attacker_server_project
# Add the project files to this folder

Step 2: Set Up a Python Virtual Environment
Using a virtual environment is highly recommended to avoid conflicts with other Python projects.

# For Windows
python -m venv venv
.\venv\Scripts\activate

# For macOS / Linux
python3 -m venv venv
source venv/bin/activate

You will know the environment is active when you see (venv) at the beginning of your command prompt.

Step 3: Install Dependencies
Install the required Python packages using the pip package manager and the provided requirements.txt file.

pip install -r requirements.txt

Step 4: Run the Malicious Server
Start the server. It will automatically create the necessary malicious files and begin listening for connections.

python attacker_server.py

Upon successful startup, you will see output in your console indicating that the server is running on http://127.0.0.1:5001. Keep this terminal window open.

Simulating the Attack
To perform the live attack demonstration:

Run your main OTA Update Visual Simulator GUI.

Run this Malicious OTA Update Server in a separate terminal.

In your GUI, you will need a mechanism (e.g., a button or a configuration change) to switch the TCU's target URL from the legitimate server (:5000) to this malicious one (:5001).

Observe the logs on both the GUI and the attacker server's terminal to see the attack unfold in real-time.