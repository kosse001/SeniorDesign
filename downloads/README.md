# Download Network Knight Beta 2

**[Download the complete Windows package](https://github.com/kosse001/SeniorDesign/raw/refs/heads/main/downloads/Network-Knight-Beta-2.zip)**

## How to install

**Requirements:** Windows 10/11 x64 and a web browser. The installer includes Python, FastAPI, the built React dashboard and the required Isolation Forest libraries. No CMD, separate Python/Node installation or dependency download is needed for the included monitoring components.

1. Click the **Download Network Knight Beta 2** link above. Use this package instead of downloading the entire repository.
2. Right-click the downloaded ZIP and choose **Extract All**. Open the extracted folder.
3. Double-click **01 - INSTALL NETWORK KNIGHT** (type: **Application**). Windows may hide the `.exe` extension. Do not open the Python source files in Extras.
4. Follow the installer. Keep **Start monitoring automatically when I sign in to Windows** selected, then finish and open Network Knight.
5. For your main computer, choose **Central server + this computer's agent** in **Setup**.
6. Enter a company/lab name, choose an administrator username and a password of at least **12 characters**, and confirm the password. There is no shared default account.
7. Keep port **8787**. If an older server is already using it, choose **8788** or stop the older server first.
8. Click **Save setup and start monitoring**. Wait for the local agent to check in, then sign in with your new account when the browser opens.

If the browser does not open, check the status message in the Network Knight control window and select **Open dashboard** when available. The default local address is **http://127.0.0.1:8787/**; use your chosen port if you changed it.

This beta is unsigned. Follow your organization's software-approval process if Windows blocks installation; do not disable antivirus. The installed application is named **Network Knight Beta AI**, while this download is called **Beta 2**.

## How to use

1. Open **Network Knight** from your desktop or Start menu and choose **Open dashboard**.
2. Sign in. As an administrator, open **Agent health** to confirm the computer is connected and its sources are collecting successfully.
3. Open **Event logs** to search/filter real events. Use **All history** or **This tab's session** to control the view.
4. Open **Alerts → Inspect evidence** to investigate. Analysts/admins can **Acknowledge**, **Resolve** or **Reopen** an alert; these actions record investigation progress, not remediation of the computer.
5. Use the control window's **Stop monitoring** or **Start monitoring** as needed. Closing the browser leaves monitoring running.

For all usage details, permissions and status messages, see [How to use](../network_knight_beta2/README.md#how-to-use). For additional computers and troubleshooting, follow the [setup guide](../network_knight_beta2/QUICK_START.md).

The package includes optional developer source under Extras. `SHA256SUMS.txt` is integrity information, not a program to run. Test installers and separate source-only downloads are excluded from this folder.

Read the [verification record and limitations](../network_knight_beta2/INSTALLER_VERIFICATION.md) before lab testing.
