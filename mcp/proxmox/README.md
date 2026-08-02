# Proxmox MCP Server (Read-Only)

A local MCP server for Claude Code that provides read-only access to Proxmox VE via its REST API.

## Setup

1. **Create Python virtual environment:**

   ```bash
   cd /home/ben/projects/afpa-infra-rebuild/mcp/proxmox
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Create Proxmox API token:**

   - Log into your Proxmox web interface
   - Navigate to `Datacenter` → `Permissions` → `API Tokens`
   - Click `Add` to create a new token
   - Select a user (e.g., `root@pam` or a dedicated user)
   - Give it a token ID (e.g., `claude-mcp`)
   - **Important:** For read-only access, ensure the token has appropriate privileges:
     - `VM.Audit` (for VM listing/status)
     - `VM.Monitor` (for VM monitoring)
     - `Sys.Audit` (for node status)
     - `Datastore.Audit` (optional, for storage info)
   - Copy the generated token secret immediately (you won't see it again)

3. **Configure credentials:**

   ```bash
   cp proxmox.env.example proxmox.env
   # Edit proxmox.env with your actual values
   ```

   Required values:
   - `PROXMOX_BASE_URL`: Full HTTPS URL (e.g., `https://192.168.1.100:8006`)
   - `PROXMOX_TOKEN_ID`: Format `USER@REALM!TOKENNAME` (e.g., `root@pam!claude-mcp`)
   - `PROXMOX_TOKEN_SECRET`: The token secret from Proxmox

   Optional:
   - `PROXMOX_VERIFY_TLS`: Set to `false` for self-signed certificates (not recommended)
   - `PROXMOX_CA_BUNDLE`: Path to custom CA certificate
   - `PROXMOX_TIMEOUT`: API timeout in seconds (default: 60)

4. **Register with Claude Code:**

   The MCP server is automatically registered in `.mcp.json`. If you need to manually verify:

   ```json
   {
     "mcpServers": {
       "proxmox-readonly": {
         "command": "/home/ben/projects/afpa-infra-rebuild/mcp/proxmox/.venv/bin/python",
         "args": [
           "/home/ben/projects/afpa-infra-rebuild/mcp/proxmox/server.py"
         ]
       }
     }
   }
   ```

## Testing

1. **Start the server manually:**

   ```bash
   cd /home/ben/projects/afpa-infra-rebuild/mcp/proxmox
   source .venv/bin/activate
   python server.py
   ```

   You should see the server start and wait for stdin.

2. **Verify in Claude Code:**

   - Restart Claude Code or reload MCP servers
   - Use the `ListMcpResourcesTool` to check available tools
   - Tools should appear with `proxmox-readonly` as the server name

## Available Tools (Read-Only)

- `list_nodes()`: List all Proxmox nodes
- `list_qemu_vms(node)`: List QEMU/KVM virtual machines on a node
- `list_lxc_containers(node)`: List LXC containers on a node
- `get_node_status(node)`: Get detailed status of a specific node
- `get_qemu_status(node, vmid)`: Get status of a specific QEMU VM
- `get_lxc_status(node, vmid)`: Get status of a specific LXC container
- `get_qemu_config(node, vmid)`: Get configuration of a specific QEMU VM
- `get_lxc_config(node, vmid)`: Get configuration of a specific LXC container
- `list_tasks(node, limit=20)`: List recent tasks on a node

## Security Notes

- The `.venv` directory and `proxmox.env` file are excluded from git
- All tools are read-only in this phase
- TLS verification is enabled by default (disable only for testing with self-signed certs)
- API tokens should have minimal required privileges
- Never commit `proxmox.env` to version control

## API Reference

- [Proxmox VE API Documentation](https://pve.proxmox.com/pve-docs/api-viewer/)
- All tools map directly to Proxmox API endpoints
- Error responses include HTTP status and message from Proxmox