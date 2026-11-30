"""Official runner entry point for the configurable structural-repair version.

Add this export directory to PYTHONPATH, then pass --method submission_v2.py.
The original submission.py remains the V1 comparison baseline.
"""

from sql_repair_v2.agent import StructuralRepairAgent, load_config


def create_agent(checkpoint=None):
    return StructuralRepairAgent(load_config(checkpoint))
