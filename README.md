# Network Configuration Auditor

**Network support | IPv4 | Troubleshooting | Python**

An offline network configuration review tool for practice scenarios. It detects malformed addresses, duplicate host IPs within a segment, unusable host addresses and invalid directly connected gateways. It does not scan networks, send traffic, change devices or test DNS reachability.

## Lab design

```mermaid
flowchart LR
  A[Host plan CSV] --> B[Address and CIDR validation]
  B --> C[Duplicate IP review by segment]
  B --> D[Gateway review]
  C --> E[JSON findings]
  D --> E
```

## Run the demo

Python 3.10+; standard library only.

```sh
python audit.py lab_hosts.csv
python -m unittest -v
```

The sample uses reserved documentation addresses and intentionally contains two issues.

| Affected host | Finding | Lab remediation |
|---|---|---|
| client-01, client-02 | Duplicate IP in lab-a | Assign client-02 an unused IP |
| client-03 | Gateway outside its subnet | Select a usable gateway in lab-b |

A review report returns exit code 1. Clean input returns 0. Invalid file/CSV headers produce a CLI error.

## Troubleshooting playbook

1. Check the interface IPv4 address, prefix and default gateway.
2. Verify the intended segment and ensure the address is not in use.
3. Verify local link status and gateway reachability using authorized systems.
4. Confirm DNS settings; test resolution using a local lab hostname.
5. Record the finding, change and verification outcome in a ticket.

## Boundaries

The audit assumes a directly connected IPv4 gateway and segment labels supplied by the operator. It does not validate VLAN configurations, routing policy, DNS service availability or production change approvals. All sample details are fictional.

Eight automated tests cover valid input, duplicates, segment isolation, gateway errors, broadcast addresses, malformed input and DNS syntax.

AI-assisted learning project for Robiul Hossen. [LinkedIn](https://www.linkedin.com/in/robiul-hossen-296133412/)
