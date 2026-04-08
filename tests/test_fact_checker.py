import pytest
from mempalace.knowledge_graph import KnowledgeGraph
from mempalace.fact_checker import ContradictionDetector
import os

def test_fact_checker_attribution_conflict():
    kg = KnowledgeGraph(":memory:")
    checker = ContradictionDetector(kg)
    
    kg.add_triple("Maya", "assigned_to", "auth-migration", valid_from="2026-01-01")
    
    # Should catch that Soren didn't do it
    is_contra, reason = checker.check_contradiction("Soren", "completed", "auth-migration")
    assert is_contra is True
    assert "Maya was assigned, not Soren" in reason
    
    # Should allow Maya to do it
    is_contra, reason = checker.check_contradiction("Maya", "completed", "auth-migration")
    assert is_contra is False

def test_fact_checker_stale_date():
    kg = KnowledgeGraph(":memory:")
    checker = ContradictionDetector(kg)
    
    kg.add_triple("Sprint 42", "ends_on", "Friday")
    
    is_contra, reason = checker.check_contradiction("Sprint 42", "ends_on", "Thursday")
    assert is_contra is True
    assert "stale_date" in reason

def test_fact_checker_status_conflict():
    kg = KnowledgeGraph(":memory:")
    checker = ContradictionDetector(kg)
    
    kg.add_triple("Kai", "resigned", "ComarAI")
    
    is_contra, reason = checker.check_contradiction("Kai", "employed", "ComarAI")
    assert is_contra is True
    assert "status conflict" in reason
