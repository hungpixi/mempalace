import logging
from datetime import datetime
try:
    from .knowledge_graph import KnowledgeGraph
except ImportError:
    pass

logger = logging.getLogger("mempalace_factchecker")

class ContradictionDetector:
    def __init__(self, kg):
        self.kg = kg

    def check_contradiction(self, subject: str, predicate: str, obj: str, valid_from: str = None) -> tuple[bool, str]:
        """
        Evaluate if a new fact contradicts existing facts in the Knowledge Graph.
        Returns a tuple: (is_contradiction: bool, reason: str)
        """
        # Rule 1: Attribution conflict
        # E.g., someone "completed" a task assigned to someone else
        if predicate.lower() in ["completed", "finished", "resolved"]:
            # Check incoming facts to the object (the task)
            incoming = self.kg.query_entity(obj, direction="incoming")
            for fact in incoming:
                if fact["predicate"].lower() in ["assigned_to", "working_on", "handling"]:
                    if fact["subject"].lower() != subject.lower() and fact["valid_to"] is None:
                        return True, f"attribution conflict — {fact['subject']} was assigned, not {subject}"

        # Rule 2: Single-value constraints (e.g. deadlines, ends_on)
        if predicate.lower() in ["ends_on", "due_date", "deadline"]:
            existing = self.kg.query_entity(subject, direction="outgoing")
            for fact in existing:
                if fact["predicate"].lower() == predicate.lower() and fact["valid_to"] is None:
                    if fact["object"].lower() != obj.lower():
                        return True, f"stale_date — current {subject} {predicate} {fact['object']} (updated previously)"

        # Rule 3: Mutually exclusive states (e.g., employed vs terminated)
        if predicate.lower() in ["employed", "active"]:
            existing = self.kg.query_entity(subject, direction="outgoing")
            for fact in existing:
                if fact["predicate"].lower() in ["terminated", "resigned"] and fact["valid_to"] is None:
                    return True, f"status conflict — {subject} is marked as {fact['predicate']}"

        return False, ""
