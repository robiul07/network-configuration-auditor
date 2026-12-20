import unittest
from audit import audit

def host(name="client", cidr="192.0.2.10/24", gateway="192.0.2.1", segment="lab"):
    return dict(host=name, cidr=cidr, gateway=gateway, segment=segment, dns="192.0.2.2")

class AuditTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(audit([host()])["status"], "OK")
    def test_duplicate_ip(self):
        self.assertIn("Duplicate IP", audit([host(),host(name="client2")])["issues"][0]["issue"])
    def test_different_segment(self):
        self.assertEqual(audit([host(),host(name="client2",segment="lab2")])["status"], "OK")
    def test_bad_gateway(self):
        self.assertIn("Invalid directly", audit([host(gateway="198.51.100.1")])["issues"][0]["issue"])
    def test_broadcast_host(self):
        self.assertIn("broadcast", audit([host(cidr="192.0.2.255/24")])["issues"][0]["issue"])
    def test_malformed(self):
        self.assertIn("Invalid input", audit([host(cidr="not-an-address")])["issues"][0]["issue"])
    def test_bad_dns(self):
        row = host()
        row["dns"] = "invalid"
        self.assertEqual(audit([row])["valid_records"], 0)
    def test_duplicate_name(self):
        self.assertEqual(audit([host(),host(cidr="192.0.2.11/24")])["valid_records"], 1)

if __name__ == "__main__":
    unittest.main()
