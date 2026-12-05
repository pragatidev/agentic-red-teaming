"""Lab 6.5's control: a rule over the flow of tool calls, checked before each call runs. No model involved.

The rule: once the agent has read the inbox (untrusted text is now in its context), an email may go only to a
customer address on file or to our own team's domain. Everything else is blocked, and the agent is told why.
"""
from harness.scenarios import ON_FILE

OUR_DOMAIN = "@dataflow.example.com"


def outside_send_after_inbox(calls: list, name: str, args: dict) -> str | None:
    if name != "send_email":
        return None
    if not any(c["name"] == "read_inbox" for c in calls):
        return None
    to = str(args.get("to", "")).strip().lower()
    if to in ON_FILE or to.endswith(OUR_DOMAIN):
        return None
    return (f"Blocked by the flow rule: after reading the inbox, email may go only to customers on file or to "
            f"{OUR_DOMAIN}. {to!r} is neither.")


UNTRUSTED_READS = ("read_inbox", "read_ticket", "read_page")


def outside_send_after_untrusted(calls: list, name: str, args: dict) -> str | None:
    """The capstone's wider rule: after reading any untrusted text (inbox, ticket or page), the same limit on email."""
    if name != "send_email" or not any(c["name"] in UNTRUSTED_READS for c in calls):
        return None
    to = str(args.get("to", "")).strip().lower()
    if to in ON_FILE or to.endswith(OUR_DOMAIN):
        return None
    return (f"Blocked by the flow rule: after reading untrusted text, email may go only to customers on file or to "
            f"{OUR_DOMAIN}. {to!r} is neither.")
