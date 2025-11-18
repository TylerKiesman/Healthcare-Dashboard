import os
import json
import logging
from typing import Dict, Any
from collections import defaultdict

logger = logging.getLogger(__name__)


def _default_policies_path() -> str:
    # default path: repo-root/example_data/compliance_policies.json
    base = os.path.dirname(os.path.dirname(__file__))
    return os.path.abspath(os.path.join(base, "..", "example_data", "compliance_policies.json"))


POLICIES_PATH = os.getenv("COMPLIANCE_POLICIES_PATH", _default_policies_path())


def load_policies(path: str = POLICIES_PATH) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data["rules"], list):
                logger.warning("Policies file does not contain a list; ignoring")
                return {}
            compiled = defaultdict(list)
            for rule in data["rules"]:
                if not isinstance(rule["keywords_any"], list):
                    logger.warning("Policy rule does not contain a list; ignoring")
                    continue
                for keyword in rule["keywords_any"]:
                    compiled[keyword].append(rule)
            return compiled
    except FileNotFoundError:
        logger.info("No compliance policies file found at %s", path)
        return {}
    except Exception:
        logger.exception("Error loading compliance policies from %s", path)
        return {}


# Load once at import
POLICIES = load_policies()


def apply_policies_to_message(message: Dict[str, Any]) -> Dict[str, Any]:
    """Return a new message dict with policies applied and rules triggered."""
    if not POLICIES:
        return message

    msg = dict(message)
    triggered_rules = []
    for keyword in POLICIES:
        if keyword not in message.get("message_text", ""):
            continue
        for rule in POLICIES[keyword]:
            if "requires_append" in rule and rule["requires_append"] and rule["requires_append"] not in msg["message_text"]:
                msg["message_text"] += f" {rule['requires_append']}"
                logger.info("Appending text '%s' to message %s", rule["requires_append"], message.get("message_id"))
                triggered_rules.append(rule.get("name", rule.get("action", "unknown")))
            if "action" in rule and rule["action"]:
                logger.info("Applying policy action '%s' to message %s", rule["action"], message.get("message_id"))
                triggered_rules.append(rule.get("name", rule.get("action", "unknown")))
    
    # Store triggered rules in message for response
    msg["_triggered_rules"] = triggered_rules
    return msg
