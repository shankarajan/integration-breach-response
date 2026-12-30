# Revocation playbook

Use this after `breach_scope scope` gives you the order. Test each step **before** you need it.

**Before you revoke**

- [ ] Write the time and your name in the [evidence log](evidence-log.md)
- [ ] Export the logs for the last 90 days, because some platforms keep them only briefly
- [ ] Record the current setup: permissions, last use and owner
- [ ] Tell the owner what will stop working

Do not wait for perfect logs if data is still leaving. Stop it first.

**Changing a key is not always enough.** Tokens that were already issued can keep working until they expire. That is why each row has two parts.

| Platform | Stop new access | End access already given | Source |
|---|---|---|---|
| Microsoft Entra app | Disable the enterprise application. Remove unknown secrets and certificates | Revoke its consent grants and user sessions. Access tokens may last until they expire | [Compromised app playbook](https://learn.microsoft.com/en-us/security/operations/incident-response-playbook-compromised-malicious-app) |
| Azure Copilot | Turn off availability in the Azure Copilot admin center | Revoke the affected user's sessions, because it uses the user's permissions | [Manage access](https://learn.microsoft.com/en-us/azure/copilot/manage-access) |
| AWS access key | Set the key to inactive. Delete it later, after the investigation | Deny the user's older sessions | [Revoke role sessions](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html) |
| AWS role | Remove the outside account or provider from the trust policy | Use **Revoke active sessions** on the role | Same page |
| Google Cloud service account | Disable the key, or the account | Use a deny policy for active tokens | [Compromised credentials](https://docs.cloud.google.com/docs/security/compromised-credentials) |
| VMware Cloud Foundation | Disable the service account in vCenter SSO or your identity provider | End its sessions in the vSphere Client session list | Your vendor documentation |
| SaaS connected app | Block or uninstall the connected app | Revoke its OAuth and refresh tokens | The SaaS vendor |
| MCP server | Remove it from the gateway or client list | Revoke every credential it held | Your gateway |

**After you revoke**

- [ ] Try the old credential from a safe place. It must fail
- [ ] Look for new accounts, keys, consent grants, forwarding rules and scheduled jobs created during the incident
- [ ] Search the exposed data for other secrets, such as keys pasted into support tickets, and rotate those too
- [ ] Issue a new credential only when the cause is understood, with less access than before
