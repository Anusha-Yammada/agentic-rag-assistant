from typing import Dict, Any

class MockBusinessAPIService:
    """Simulates an external enterprise business API (e.g., ticket status, SLA policy, system status)."""

    def __init__(self):
        self.systems_db = {
            "payment_gateway": {"status": "OPERATIONAL", "uptime": "99.98%", "region": "us-east-1", "latency_ms": 42},
            "auth_service": {"status": "DEGRADED", "uptime": "98.50%", "region": "us-west-2", "latency_ms": 310},
            "vector_search_cluster": {"status": "OPERATIONAL", "uptime": "99.99%", "region": "us-east-1", "latency_ms": 15},
            "analytics_pipeline": {"status": "OPERATIONAL", "uptime": "99.90%", "region": "eu-central-1", "latency_ms": 88}
        }
        self.policy_db = {
            "tier_1_sla": "2-hour response time for Critical severity, 8-hour response for High severity.",
            "refund_policy": "Full refunds are available within 30 days of purchase for enterprise tiers.",
            "maintenance_window": "Weekly scheduled maintenance occurs Sundays from 02:00 to 04:00 UTC."
        }

    def check_system_status(self, service_name: str = "all") -> Dict[str, Any]:
        """Look up system status, SLA, or health metrics for microservices."""
        service_key = service_name.lower().strip().replace(" ", "_")
        if service_key == "all" or not service_key:
            return {"services": self.systems_db, "summary": "3/4 services OPERATIONAL, 1 DEGRADED"}

        if service_key in self.systems_db:
            return {"service": service_key, "data": self.systems_db[service_key]}

        return {
            "service": service_name,
            "error": "Service not found",
            "available_services": list(self.systems_db.keys())
        }

    def lookup_enterprise_policy(self, topic: str) -> Dict[str, Any]:
        """Look up official SLA policy or operational guidelines."""
        topic_clean = topic.lower().strip().replace(" ", "_")
        for key, val in self.policy_db.items():
            if key in topic_clean or topic_clean in key:
                return {"topic": key, "policy_text": val}

        return {
            "topic": topic,
            "policy_text": "General Policy: All critical incidents require immediate triage. For specific SLAs, contact support lead."
        }

mock_business_api = MockBusinessAPIService()
