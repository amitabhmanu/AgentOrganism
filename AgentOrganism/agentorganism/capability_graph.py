from __future__ import annotations
from dataclasses import asdict, dataclass

WORKFLOW_CAPABILITIES = {
    "quality-review": ["repository_summarization", "test_discovery", "secret_pattern_scanning"],
    "software-development": ["use_case_analysis", "python_implementation", "test_execution", "secret_pattern_scanning"],
}

KEYWORD_CAPABILITIES = {
    "documentation": ["repository_summarization", "document_generation"],
    "readme": ["repository_summarization", "document_generation"],
    "brd": ["document_generation"],
    "design": ["document_generation"],
    "test": ["test_discovery", "test_execution"],
    "pytest": ["test_execution"],
    "regression": ["test_discovery", "test_execution"],
    "security": ["secret_pattern_scanning", "unsafe_command_review"],
    "secret": ["secret_pattern_scanning"],
    "unsafe": ["unsafe_command_review"],
    "release": ["release_readiness", "changelog_preparation"],
    "develop": ["use_case_analysis", "python_implementation", "test_execution"],
    "build": ["use_case_analysis", "python_implementation", "test_execution"],
    "implement": ["use_case_analysis", "python_implementation", "test_execution"],
    "use case": ["use_case_analysis", "python_implementation", "test_execution"],
    "calculator": ["math_implementation"],
    "divide": ["math_implementation"],
    "multiply": ["math_implementation"],
    "arithmetic": ["math_implementation"],
    "palindrome": ["string_implementation"],
}

WORKFLOW_ROLE_ORDER = {
    "software-development": ["product", "developer", "math-developer", "api-developer", "unit-test-specialist", "testing", "security"],
    "quality-review": ["documentation", "testing", "security"],
}

CAPABILITY_ROLES = {
    "repository_summarization": ["documentation"],
    "document_generation": ["documentation"],
    "test_discovery": ["testing"],
    "test_execution": ["testing"],
    "test_gap_analysis": ["testing"],
    "secret_pattern_scanning": ["security"],
    "unsafe_command_review": ["security"],
    "release_readiness": ["release"],
    "changelog_preparation": ["release"],
    "use_case_analysis": ["product"],
    "acceptance_criteria": ["product"],
    "python_implementation": ["developer"],
    "artifact_generation": ["developer"],
    "math_implementation": ["math-developer"],
    "string_implementation": ["developer"],
    "api_implementation": ["api-developer"],
    "unit_test_generation": ["unit-test-specialist"],
}

@dataclass
class CapabilityResolution:
    workflow_type: str | None
    requested_goal: str
    capabilities: list[str]
    roles: list[str]
    rationale: list[str]
    capability_roles: dict[str, list[str]]

    def to_dict(self):
        return asdict(self)


def infer_capabilities(goal: str, workflow_type: str | None = None) -> list[str]:
    capabilities = set(WORKFLOW_CAPABILITIES.get(workflow_type or "", []))
    lower = goal.lower()
    for keyword, values in KEYWORD_CAPABILITIES.items():
        if keyword in lower:
            capabilities.update(values)
    return sorted(capabilities)


def roles_for_capabilities(capabilities: list[str], workflow_type: str | None = None) -> tuple[list[str], dict[str, list[str]], list[str]]:
    roles: list[str] = []
    mapping: dict[str, list[str]] = {}
    rationale: list[str] = []
    for capability in capabilities:
        cap_roles = CAPABILITY_ROLES.get(capability, [])
        mapping[capability] = list(cap_roles)
        if cap_roles:
            rationale.append(f"Capability {capability} maps to role(s): {', '.join(cap_roles)}")
        else:
            rationale.append(f"Capability {capability} has no mapped role")
        for role in cap_roles:
            if role not in roles:
                roles.append(role)
    preferred = WORKFLOW_ROLE_ORDER.get(workflow_type or "", [])
    if preferred:
        roles = [role for role in preferred if role in roles] + [role for role in roles if role not in preferred]
    return roles, mapping, rationale


def resolve_goal(goal: str, workflow_type: str | None = None) -> CapabilityResolution:
    capabilities = infer_capabilities(goal, workflow_type)
    roles, mapping, rationale = roles_for_capabilities(capabilities, workflow_type)
    if workflow_type:
        rationale.insert(0, f"Workflow {workflow_type} contributes baseline capabilities: {', '.join(WORKFLOW_CAPABILITIES.get(workflow_type, [])) or 'none'}")
    return CapabilityResolution(workflow_type, goal, capabilities, roles, rationale, mapping)
