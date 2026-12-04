# Install Network Knight Beta 2

Use the **Beta 2 download linked on the repository home page**. You do not need to download every historical build or install developer tools.

## Main computer: dashboard and local monitoring

1. Download `Network-Knight-Beta-2.zip` and right-click it → **Extract All**. Do not run setup from inside the compressed archive.
2. Open the extracted folder. Double-click **01 - INSTALL NETWORK KNIGHT** (type: Application). Windows may hide the `.exe` ending.
3. Follow the installer. Keep **Start monitoring automatically when I sign in to Windows** selected. Finish and open Network Knight.
4. On **Setup**, select **Central server + this computer's agent**.
5. Enter a company/lab name, an administrator username and a password of at least 12 characters. Confirm the password. There is no shared default login.
6. Keep port **8787**, or use **8788** if an older Network Knight server already occupies it.
7. Click **Save setup and start monitoring**. The browser opens after the local agent checks in. Sign in with the account you just created.
8. Open **Agent health** to check both connectivity and source status. Then open **Event logs**, **Alerts**, and **Network connections**. Only real collected data appears; a new installation may initially be empty.

If the browser does not open, read the control-window status. When the server is available, select **Open dashboard**. For the default local configuration, the address is `http://127.0.0.1:8787/` (use your chosen port).

The installer bundles Python, FastAPI, React's built dashboard and Isolation Forest libraries. No CMD, separate Python/Node installation or dependency download is needed for these components. The installed application is still named **Network Knight Beta AI**; **Beta 2** is this distribution's version.

## Everyday use

- Open **Network Knight** from the desktop or Start menu to see status, open the dashboard, or start/stop monitoring.
- Monitoring starts when you sign in to Windows, if that option remains selected. It is not a service that runs before sign-in.
- Closing the browser or control window leaves monitoring running. **Stop monitoring** stops it until you start it again or sign in again. Uncheck automatic startup to keep it off across sign-ins.
- A dashboard administrator account and Windows administrator permission are different. Some Windows Security sources need elevated access. The control window offers **Restart with administrator access**; Windows asks for approval. Normal sign-in startup does not silently elevate.
- Check **Agent health** after startup. A connected agent can still have a denied or disabled source; connectivity alone does not mean all logs are being collected.

## Additional computers on the lab network

1. On the central computer, stop monitoring before changing Setup. Enable HTTPS sharing and supply the server's LAN IP/DNS name, server certificate, private key and trusted CA PEM files. Follow [CLOSED_NETWORK.md](CLOSED_NETWORK.md) for certificate creation and the restricted firewall configuration.
2. Use the dashboard's device enrollment controls to create a separate credential for each computer. Give each device a friendly name and asset tag.
3. Install the same Beta 2 package on each additional Windows computer. Choose **Agent only**, enter the central server's HTTPS address, that device's credential and the trusted CA file when needed.
4. Save and start monitoring. Confirm the device's identity, recent check-in and source health on the central dashboard. Generate an authorized real event and confirm it belongs to that device.

Localhost (`127.0.0.1`) refers to each computer itself; remote agents need the central computer's reachable LAN address. Setup does not automatically create certificates, change firewall rules or install a browser extension. Do not share one device credential among computers.

## Common problems

| What you see | What to do |
| --- | --- |
| Port already in use | Stop the older server or select another port. Setup will not kill another program. |
| Waiting | Check the server address, server status, network access and HTTPS certificate. Wait for a verified check-in. |
| Attention / Security source denied | Read the source error. Request Windows administrator access or appropriate log-reading rights. |
| Credential rejected | Check that the device has its own valid enrollment. For a replacement installation, replace its credential in the central dashboard. |
| No alerts yet | Check collector health and the event time/device filters. Normal events do not necessarily trigger alerts; no demonstration alerts are preloaded. |
| AI libraries available, model not trained | The libraries are installed, but the model still needs collected data. Availability does not establish model accuracy. |
| Setup is blocked by Windows | This beta is unsigned. Use the team's trusted download and follow your organization's software-approval process; do not disable antivirus. |

Use **Open diagnostic log** for startup details. For general installation help, see [INSTALLATION.html](INSTALLATION.html) in the downloaded package; GitHub displays that file as source.

## Data, backup and uninstall

Data is stored in `%LOCALAPPDATA%\NetworkKnightBeta\Data` for the Windows user running the app. It includes private logs, accounts and agent credentials. Stop monitoring before backing up the entire folder. Do not upload it to GitHub.

Uninstall removes the application and its startup entry but preserves the Data folder. Reinstall can reuse it. Older Alpha/Beta working folders are not automatically migrated or deleted, and entering a new password in Setup does not reset an existing administrator account.

See [INSTALLER_VERIFICATION.md](INSTALLER_VERIFICATION.md) for completed checks and remaining acceptance work. This is a Windows x64 beta for supervised testing, not a production security product.
