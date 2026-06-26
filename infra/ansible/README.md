# FlowPilot Ansible Configuration

Ansible playbooks and roles for configuring FlowPilot infrastructure nodes.

## 🎯 Purpose

Ansible handles OS-level configuration that Terraform doesn't manage:
- System hardening and security
- Monitoring agent installation
- Kubernetes node optimization
- User and permission management

## 📁 Structure

```
ansible/
├── ansible.cfg           # Ansible configuration
├── inventories/          # Environment-specific inventories
│   ├── dev/
│   ├── staging/
│   └── prod/
│       └── hosts.ini     # Production hosts
├── playbooks/
│   └── site.yml          # Main playbook
└── roles/
    ├── common/           # Base system configuration
    ├── docker/           # Docker installation
    ├── k8s-node/         # Kubernetes node setup
    └── monitoring/       # Monitoring agents
```

## 🚀 Quick Start

### Prerequisites

```bash
# Install Ansible
pip install ansible

# Or via system package manager
sudo yum install ansible  # RHEL/CentOS
sudo apt install ansible  # Debian/Ubuntu
brew install ansible      # macOS
```

### Configuration

1. **Update inventory** with your node IPs:

```bash
vi inventories/prod/hosts.ini
```

Add your EKS node IPs (get from AWS Console or Terraform output):

```ini
[eks_nodes]
node1 ansible_host=10.0.11.10
node2 ansible_host=10.0.11.20
node3 ansible_host=10.0.11.30

[worker_nodes]
worker1 ansible_host=10.0.11.40
worker2 ansible_host=10.0.11.50
```

2. **Set your SSH key path**:

```bash
# In hosts.ini
ansible_ssh_private_key_file=~/.ssh/flowpilot-prod.pem
```

### Running Playbooks

**Test connectivity first:**

```bash
ansible all -m ping
```

**Run full configuration:**

```bash
ansible-playbook playbooks/site.yml
```

**Run specific roles:**

```bash
# Only common role
ansible-playbook playbooks/site.yml --tags common

# Only monitoring
ansible-playbook playbooks/site.yml --tags monitoring

# Multiple tags
ansible-playbook playbooks/site.yml --tags "common,docker"
```

**Dry run (check mode):**

```bash
ansible-playbook playbooks/site.yml --check
```

**Verbose output:**

```bash
ansible-playbook playbooks/site.yml -v   # verbose
ansible-playbook playbooks/site.yml -vv  # more verbose
ansible-playbook playbooks/site.yml -vvv # debug
```

## 📦 Roles

### Common Role

Base system configuration for all nodes:
- Update all packages
- Install essential tools (vim, git, curl, htop, etc.)
- Configure timezone (UTC)
- Set up NTP (chronyd)
- Optimize sysctl parameters for Kubernetes
- Disable swap (K8s requirement)
- Configure SSH hardening
- Set up log rotation

**Tags:** `common`, `base`

### Docker Role

Docker installation and configuration:
- Remove old Docker versions
- Install Docker CE from official repository
- Configure Docker daemon (logging, cgroup driver)
- Start and enable Docker service
- Add users to docker group

**Tags:** `docker`, `container`

**Note:** EKS uses containerd by default, but Docker is useful for debugging.

### K8s-Node Role

Kubernetes node optimization:
- Load required kernel modules
- Install AWS CLI
- Install kubectl
- Configure kubelet CPU management
- Apply worker node taints (for dedicated worker nodes)
- Install AWS SSM agent for remote access

**Tags:** `k8s`, `kubernetes`

### Monitoring Role

Monitoring agent installation:
- Install and configure CloudWatch agent
  - System logs → CloudWatch Logs
  - System metrics (CPU, memory, disk, network) → CloudWatch
- Install Prometheus node_exporter
  - Exposes metrics on port 9100
  - Scraped by Prometheus in K8s cluster

**Tags:** `monitoring`, `observability`

## 🔐 Security Considerations

### SSH Key Management

Store SSH keys securely:

```bash
# Set restrictive permissions
chmod 400 ~/.ssh/flowpilot-prod.pem

# Use SSH agent for better security
ssh-add ~/.ssh/flowpilot-prod.pem
```

### Secrets Management

**Never commit secrets to Git!**

For sensitive variables, use:

1. **Ansible Vault:**

```bash
# Create encrypted file
ansible-vault create secrets.yml

# Edit encrypted file
ansible-vault edit secrets.yml

# Run playbook with vault
ansible-playbook playbooks/site.yml --ask-vault-pass
```

2. **Environment Variables:**

```bash
export ANSIBLE_VAULT_PASSWORD_FILE=~/.vault_pass.txt
ansible-playbook playbooks/site.yml
```

3. **AWS Secrets Manager** (best for production):

Use the `amazon.aws.aws_secret` lookup plugin.

### System Hardening

The `common` role applies several hardening measures:
- SSH root login disabled
- Password authentication disabled
- Idle SSH session timeout
- Firewall configuration
- Sysctl security parameters

## 🛠️ Common Tasks

### Adding a New Node

1. Update inventory:

```ini
[eks_nodes]
node4 ansible_host=10.0.11.40
```

2. Run playbook targeting new node:

```bash
ansible-playbook playbooks/site.yml --limit node4
```

### Updating Packages

```bash
ansible all -m yum -a "name=* state=latest" --become
```

### Collecting Facts

```bash
ansible all -m setup > facts.json
```

### Ad-hoc Commands

```bash
# Check disk usage
ansible all -a "df -h" --become

# Check memory
ansible all -a "free -m"

# Restart a service
ansible all -m systemd -a "name=docker state=restarted" --become

# Copy file to all nodes
ansible all -m copy -a "src=./config.yml dest=/etc/app/config.yml" --become
```

### Gathering Logs

```bash
# Fetch logs from all nodes
ansible all -m fetch -a "src=/var/log/messages dest=./logs/{{ inventory_hostname }}/" --become
```

## 🐛 Troubleshooting

### Connection Issues

**Problem:** `Connection timeout` or `Permission denied`

```bash
# Test SSH connection manually
ssh -i ~/.ssh/flowpilot-prod.pem ec2-user@10.0.11.10

# Check security group allows SSH (port 22) from your IP
aws ec2 describe-security-groups --group-ids sg-xxx
```

**Problem:** `Failed to become user root`

```bash
# Verify sudo permissions
ansible all -m shell -a "sudo whoami"

# Check /etc/sudoers on target node
```

### Playbook Errors

**Problem:** Task fails on some nodes

```bash
# Run playbook with verbose output
ansible-playbook playbooks/site.yml -vvv

# Run only on specific host
ansible-playbook playbooks/site.yml --limit node1

# Skip failing hosts and continue
ansible-playbook playbooks/site.yml --force-handlers
```

**Problem:** Module not found

```bash
# Install required collections
ansible-galaxy collection install amazon.aws
ansible-galaxy collection install community.general
```

### Performance Issues

**Enable fact caching** (already configured in `ansible.cfg`):

```ini
[defaults]
gathering = smart
fact_caching = jsonfile
fact_caching_connection = /tmp/ansible_facts
fact_caching_timeout = 3600
```

**Use SSH pipelining** (already enabled):

```ini
[defaults]
pipelining = True
```

## 📊 Best Practices

### 1. Idempotency

All tasks should be idempotent (safe to run multiple times):

✅ **Good:**
```yaml
- name: Install package
  yum:
    name: nginx
    state: present
```

❌ **Bad:**
```yaml
- name: Install package
  shell: yum install -y nginx
```

### 2. Use Modules, Not Shell

Prefer Ansible modules over `shell`/`command`:

```yaml
# Good - uses module
- name: Create directory
  file:
    path: /opt/app
    state: directory

# Bad - uses shell
- name: Create directory
  shell: mkdir -p /opt/app
```

### 3. Handlers for Service Restarts

Use handlers to restart services only when needed:

```yaml
tasks:
  - name: Update config
    copy:
      src: nginx.conf
      dest: /etc/nginx/nginx.conf
    notify: restart nginx

handlers:
  - name: restart nginx
    systemd:
      name: nginx
      state: restarted
```

### 4. Use Tags

Tag tasks for selective execution:

```yaml
- name: Install monitoring
  yum:
    name: node_exporter
  tags: ['monitoring', 'prometheus']
```

### 5. Variable Precedence

From lowest to highest:
1. Role defaults
2. Inventory vars
3. Playbook vars
4. Extra vars (`-e` flag)

## 🔄 Integration with Terraform

Typical workflow:

1. **Terraform** provisions infrastructure:
   ```bash
   cd infra/terraform/environments/prod
   terraform apply
   ```

2. **Get node IPs** from Terraform output or AWS Console

3. **Update Ansible inventory** with node IPs

4. **Run Ansible** to configure nodes:
   ```bash
   cd infra/ansible
   ansible-playbook playbooks/site.yml
   ```

5. **DevOps team** deploys applications via Helm

## 📚 Additional Resources

- [Ansible Documentation](https://docs.ansible.com/)
- [Ansible Best Practices](https://docs.ansible.com/ansible/latest/user_guide/playbooks_best_practices.html)
- [AWS Ansible Collection](https://docs.ansible.com/ansible/latest/collections/amazon/aws/index.html)

## 🤝 Team Handoff

**Infrastructure Team** (you are here):
- ✅ Provision cloud resources (Terraform)
- ✅ Configure system-level settings (Ansible)
- ✅ Set up monitoring agents

**Next: DevOps Team**
- Kubernetes cluster configuration
- Helm chart deployment
- CI/CD pipeline setup
- Application deployment

---

**Questions?** Contact the Infrastructure team lead.
